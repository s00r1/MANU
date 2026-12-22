"""Profile requests should reach the local consent dialogue, including as a guest."""

import asyncio
import json
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

import test_long_audio as audio
from manu.core import Store
from manu.enrollment import enroll
from manu.live import Live
from manu.local import Local, wants_enrollment


class Commands(unittest.TestCase):
    def test_explicit_and_transcribed_requests(self):
        for phrase in (
            "Crée-moi un profil afin que tu me reconnaisses parmi les autres personnes",
            "crée moi un profil afin que tu me reconnaisse parmi les autres personnes",
            "moi un profil afin que tu me reconnaisse parmi les autres personnes",
            "Peux-tu me créer un profil vocale pour me reconnaître ?",
            "Tu peux me créer un profil vocal ?",
            "Je veux que tu crées mon profil",
            "Crée un profil pour moi",
            "Enregistre ma voix, s’il te plaît.",
            "Apprends à reconnaître ma voix",
            "J’aimerais créer mon profil",
            "Fais-moi un profil pour que tu puisses me reconnaître",
        ):
            self.assertTrue(wants_enrollment(phrase), phrase)

    def test_no_passive_enrollment(self):
        for phrase in (
            "Comment créer un profil ?",
            "Je ne veux pas créer de profil",
            "Je m’appelle Jules",
            "Rappelle-moi de créer mon profil demain",
            "Crée un profil pour Alice",
            "Crée un profil sur YouTube",
            "Ne crée pas de profil",
            "Est-ce que tu connais mon prénom ?",
            "Je parle de mon profil",
            "Supprime mon profil",
        ):
            self.assertFalse(wants_enrollment(phrase), phrase)


class GuestDialogue(unittest.IsolatedAsyncioTestCase):
    stream = audio.AudioTests.stream
    session = audio.AudioTests.session

    def setUp(self):
        audio.AudioTests.setUp(self)
        self.store.config["free_search"] = False
        self.state["pending_prompt"] = "Aide-moi à configurer la reconnaissance de ma voix"

    def tool(self, args=None):
        return {
            "toolCall": {
                "functionCalls": [
                    {"name": "manu_profile", "id": "profile1", "args": args or {"action": "enroll"}}
                ]
            }
        }

    async def test_gemini_can_only_start_local_dialogue(self):
        ws = self.stream([self.tool(), audio.COMPLETE])
        self.assertEqual(await asyncio.wait_for(self.session(), 3), "switch")
        self.assertEqual(
            self.state["speaker_handoff"], {"kind": "enroll", "profile": "invité", "sample": {}}
        )
        setup = json.loads(ws.send.await_args_list[0].args[0])["setup"]
        self.assertIn(
            "manu_profile", [tool["name"] for tool in setup["tools"][0]["functionDeclarations"]]
        )
        self.assertEqual(list(self.store.config["profiles"]), ["invité"])

    async def test_model_cannot_overwrite_voice_or_supply_consent(self):
        self.stream(
            [
                self.tool({"action": "enroll", "target": "Alice", "consent": True}),
                audio.COMPLETE,
                audio.NOTICE,
            ]
        )
        self.assertEqual(await asyncio.wait_for(self.session(), 3), "reconnect")
        self.assertNotIn("speaker_handoff", self.state)

    async def test_disabled_command_stays_disabled(self):
        self.store.config["auto_enroll"] = False
        ws = self.stream([self.tool(), audio.COMPLETE, audio.NOTICE])
        self.assertEqual(await asyncio.wait_for(self.session(), 3), "reconnect")
        setup = json.loads(ws.send.await_args_list[0].args[0])["setup"]
        self.assertNotIn(
            "manu_profile", [tool["name"] for tool in setup["tools"][0]["functionDeclarations"]]
        )
        self.assertNotIn("speaker_handoff", self.state)

    async def test_cancelled_tool_does_not_start_enrolment(self):
        self.stream(
            [
                self.tool(),
                {"toolCallCancellation": {"ids": ["profile1"]}},
                audio.COMPLETE,
                audio.NOTICE,
            ]
        )
        self.assertEqual(await asyncio.wait_for(self.session(), 3), "reconnect")
        self.assertNotIn("speaker_handoff", self.state)

    async def test_guard_routes_a_long_guest_request_before_sending_text(self):
        self.state.clear()
        self.store.config["speaker_guard"] = True
        self.local.speech.feed.return_value = {
            "text": "Crée moi un profil afin que tu me reconnaisses"
        }

        # Keep the websocket open until the local recognition task hands off.
        async def receive():
            if not getattr(receive, "opened", False):
                receive.opened = True
                return json.dumps({"setupComplete": {}})
            await asyncio.Event().wait()

        ws = self.stream([])
        ws.recv = receive
        self.assertEqual(await asyncio.wait_for(self.session(), 3), "switch")
        self.assertEqual(self.state["speaker_handoff"]["kind"], "enroll")
        self.assertEqual(ws.send.await_count, 1)


class VerifiedSpeaker(unittest.IsolatedAsyncioTestCase):
    async def test_guest_creates_a_second_profile_and_returns_after_restart(self):
        with tempfile.TemporaryDirectory() as path:
            s = Store(path)
            s.config["profiles"]["Alice"] = {
                "voice_consent": True,
                "voiceprints": [[1.0, 0.0]],
                "preferences": "jazz",
            }
            local = Local(s, {})
            local.say = AsyncMock()
            other = {"spk_frames": 140, "spk": [0.0, 1.0], "text": "bonjour"}
            replies = [other, {"text": "Jules"}, {"text": "oui"}, other, other, other]
            with patch("manu.enrollment.ask", AsyncMock(side_effect=replies)):
                self.assertEqual(await enroll(local, {}), "Jules")
            saved = Store(path)
            self.assertEqual(saved.config["profiles"]["Alice"]["preferences"], "jazz")
            self.assertEqual(len(saved.config["profiles"]["Jules"]["voiceprints"]), 3)
            reopened = Local(saved, {})
            reopened.say = AsyncMock()
            with patch("manu.enrollment.ask", AsyncMock()) as ask:
                self.assertEqual(await enroll(reopened, other), "Jules")
                ask.assert_not_awaited()

    async def test_unverified_name_cannot_replace_someone_else(self):
        with tempfile.TemporaryDirectory() as path:
            s = Store(path)
            s.config["profiles"]["Alice"] = {"voice_consent": True, "voiceprints": [[1.0, 0.0]]}
            local = Local(s, {})
            local.say = AsyncMock()
            replies = [{"spk_frames": 140, "spk": [0.0, 1.0]}, {"text": "alice"}]
            with patch("manu.enrollment.ask", AsyncMock(side_effect=replies)):
                self.assertEqual(await enroll(local, {}), "invité")
            self.assertEqual(s.config["profiles"]["Alice"]["voiceprints"], [[1.0, 0.0]])
            self.assertIn("K1", local.say.await_args.args[0])
            self.assertIn("K2", local.say.await_args.args[0])

    async def test_existing_voice_gets_feedback_without_overwrite(self):
        with tempfile.TemporaryDirectory() as path:
            s = Store(path)
            s.config["profiles"]["Alice"] = {
                "voice_consent": True,
                "voiceprints": [[1.0, 0.0]],
                "preferences": "jazz",
            }
            local = Local(s, {})
            local.say = AsyncMock()
            with patch(
                "manu.enrollment.ask",
                AsyncMock(return_value={"spk_frames": 130, "spk": [1.0, 0.0]}),
            ) as ask:
                self.assertEqual(await enroll(local, {"text": "Crée-moi un profil"}), "Alice")
            self.assertEqual(ask.await_count, 1)
            self.assertIn("Alice", local.say.await_args.args[0])
            self.assertEqual(s.config["profiles"]["Alice"]["preferences"], "jazz")
            self.assertEqual(s.config["profiles"]["Alice"]["voiceprints"], [[1.0, 0.0]])

    async def test_existing_voice_rejoins_session_without_replaying_request(self):
        with tempfile.TemporaryDirectory() as path:
            s = Store(path)
            s.config["keys"] = ["fake"]
            s.config["profiles"]["Alice"] = {"voice_consent": True, "voiceprints": [[1.0, 0.0]]}
            state = {}
            live = Live(s, state)
            calls = []

            async def session(key, profile, local):
                calls.append((profile, local.local_profile, state.get("pending_prompt") or ""))
                if profile == "invité":
                    state["speaker_handoff"] = {
                        "kind": "enroll",
                        "profile": profile,
                        "sample": {"spk_frames": 140, "spk": [1.0, 0.0]},
                    }
                    return "switch"
                raise asyncio.CancelledError

            live.session = session
            with (
                patch("manu.local.Local.wait", AsyncMock(return_value="invité")),
                patch("manu.local.Local.say", AsyncMock()),
            ):
                with self.assertRaises(asyncio.CancelledError):
                    await asyncio.wait_for(live.run(), 2)
            self.assertEqual(calls, [("invité", "invité", ""), ("Alice", "Alice", "")])
            self.assertEqual(state["last_speaker"][1:], ("matched", "Alice"))
            self.assertEqual(s.config["profiles"]["Alice"]["sessions_seen"], 1)
