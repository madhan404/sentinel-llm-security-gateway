import unittest
from sentinel_cli.scrubber import (
    calculate_shannon_entropy,
    scrub_sensitive_data,
    reverse_scrub,
    rehydrate_response,
)


class TestScrubber(unittest.TestCase):

    def test_modern_gemini_api_key_redacted(self):
        gemini_key = "AQ." + "FakeExampleGeminiKeyForUnitTestsOnly0123456789"
        prompt = f"Please test this Gemini model with key {gemini_key} now."
        clean, vault = scrub_sensitive_data(prompt)

        self.assertNotIn(gemini_key, clean)
        self.assertIn("[API_KEY_1]", clean)
        self.assertEqual(vault.get("[API_KEY_1]"), gemini_key)

        # Verify reverse hydration
        restored = reverse_scrub(clean, vault)
        self.assertEqual(restored, prompt)

    def test_legacy_google_api_key_redacted(self):
        legacy_key = "AIzaSyD3ExampleKey35CharsLongTest123456"
        prompt = f"Using legacy Google key {legacy_key} for GCP."
        clean, vault = scrub_sensitive_data(prompt)

        self.assertNotIn(legacy_key, clean)
        self.assertIn("[API_KEY_1]", clean)
        self.assertEqual(vault.get("[API_KEY_1]"), legacy_key)

        restored = reverse_scrub(clean, vault)
        self.assertEqual(restored, prompt)

    def test_database_uri_redacted(self):
        db_uri = "postgres://admin:secret456@127.0.0.1:5432/users"
        prompt = f"Hey AI, review my database connection {db_uri} please"
        clean, vault = scrub_sensitive_data(prompt)

        self.assertNotIn(db_uri, clean)
        self.assertIn("[DB_URI_1]", clean)
        self.assertEqual(vault.get("[DB_URI_1]"), db_uri)

        restored = reverse_scrub(clean, vault)
        self.assertEqual(restored, prompt)

    def test_email_redacted(self):
        email = "security.lead@enterprise-corp.com"
        prompt = f"Forward security alerts to {email} immediately."
        clean, vault = scrub_sensitive_data(prompt)

        self.assertNotIn(email, clean)
        self.assertIn("[EMAIL_1]", clean)
        self.assertEqual(vault.get("[EMAIL_1]"), email)

        restored = reverse_scrub(clean, vault)
        self.assertEqual(restored, prompt)

    def test_shannon_entropy_calculation(self):
        # Empty string
        self.assertEqual(calculate_shannon_entropy(""), 0.0)

        # Zero entropy (single repeated character)
        self.assertEqual(calculate_shannon_entropy("aaaaaaaaaaaaaaaaaaaaa"), 0.0)

        # High entropy random secret
        high_entropy_token = "9aK2mP8qL5vX1zW7bN4cR6tY"
        entropy = calculate_shannon_entropy(high_entropy_token)
        self.assertGreater(entropy, 4.2)

        # Low entropy English word (> 20 chars)
        word = "counterrevolutionaries"
        word_entropy = calculate_shannon_entropy(word)
        self.assertLess(word_entropy, 4.0)

    def test_high_entropy_secret_redacted(self):
        secret = "9aK2mP8qL5vX1zW7bN4cR6tY"
        prompt = f"Here is an unclassified token: {secret} do not leak"
        clean, vault = scrub_sensitive_data(prompt)

        self.assertNotIn(secret, clean)
        self.assertIn("[HIGH_ENTROPY_SECRET_1]", clean)
        self.assertEqual(vault.get("[HIGH_ENTROPY_SECRET_1]"), secret)

        restored = reverse_scrub(clean, vault)
        self.assertEqual(restored, prompt)

    def test_dictionary_word_not_flagged_as_high_entropy(self):
        prompt = "The documentation covers internationalization and counterrevolutionaries thoroughly."
        clean, vault = scrub_sensitive_data(prompt)

        self.assertNotIn("[HIGH_ENTROPY_SECRET_1]", clean)
        self.assertEqual(len(vault), 0)

    def test_bearer_jwt_token_redacted(self):
        jwt = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
        prompt = f"Bearer token Authorization: Bearer {jwt}"
        clean, vault = scrub_sensitive_data(prompt)

        self.assertNotIn(jwt, clean)
        self.assertIn("[JWT_TOKEN_1]", clean)
        self.assertEqual(vault.get("[JWT_TOKEN_1]"), jwt)

        restored = reverse_scrub(clean, vault)
        self.assertEqual(restored, prompt)

    def test_private_key_redacted(self):
        key_block = "-----BEGIN RSA PRIVATE KEY-----\nMIIEowIBAAKCAQEA0123456789abcdef\n-----END RSA PRIVATE KEY-----"
        prompt = f"Private cert:\n{key_block}\nKeep this safe."
        clean, vault = scrub_sensitive_data(prompt)

        self.assertNotIn(key_block, clean)
        self.assertIn("[PRIVATE_KEY_1]", clean)
        self.assertEqual(vault.get("[PRIVATE_KEY_1]"), key_block)

        restored = reverse_scrub(clean, vault)
        self.assertEqual(restored, prompt)

    def test_github_pat_redacted(self):
        pat = "ghp_1234567890abcdefghijklmnopqrstuvwxyz"
        prompt = f"Clone using {pat} from GitHub"
        clean, vault = scrub_sensitive_data(prompt)

        self.assertNotIn(pat, clean)
        self.assertIn("[GITHUB_TOKEN_1]", clean)
        self.assertEqual(vault.get("[GITHUB_TOKEN_1]"), pat)

        fine_grained = "github_pat_11AAAAAAA0123456789abcdefghijklmnopqrstuvwxyz0123456789"
        prompt2 = f"Fine grained token {fine_grained}"
        clean2, vault2 = scrub_sensitive_data(prompt2)
        self.assertNotIn(fine_grained, clean2)
        self.assertIn("[GITHUB_TOKEN_1]", clean2)

    def test_llm_provider_keys_redacted(self):
        openai = "sk-proj-abc12345678901234567890123456789"
        anthropic = "sk-ant-api03-abcdef1234567890abcdef123456"
        hf = "hf_abcdefghijklmnopqrstuvwxyz012345"

        prompt = f"Keys: OpenAI={openai}, Anthropic={anthropic}, HF={hf}"
        clean, vault = scrub_sensitive_data(prompt)

        self.assertNotIn(openai, clean)
        self.assertNotIn(anthropic, clean)
        self.assertNotIn(hf, clean)
        self.assertEqual(vault.get("[OPENAI_KEY_1]"), openai)
        self.assertEqual(vault.get("[ANTHROPIC_KEY_1]"), anthropic)
        self.assertEqual(vault.get("[HUGGINGFACE_KEY_1]"), hf)

    def test_natural_language_password_redacted(self):
        prompt = "madh'.hjy is myaws db pass how to changeit ?"
        clean, vault = scrub_sensitive_data(prompt)

        self.assertNotIn("madh'.hjy", clean)
        self.assertIn("[PASSWORD_1]", clean)
        self.assertEqual(vault.get("[PASSWORD_1]"), "madh'.hjy")

    def test_backward_compatibility_rehydrate_alias(self):
        self.assertIs(rehydrate_response, reverse_scrub)

    def test_ip_and_contextual_numbers_disambiguation(self):
        prompt = "My server is 192.168.1.50, bank account is 9876543210, call 9876543211"
        clean, vault = scrub_sensitive_data(prompt)

        self.assertNotIn("192.168.1.50", clean)
        self.assertNotIn("9876543210", clean)
        self.assertNotIn("9876543211", clean)

        self.assertIn("[IP_ADDRESS_1]", clean)
        self.assertIn("[BANK_ACCOUNT_1]", clean)
        self.assertIn("[PHONE_NUMBER_1]", clean)

        self.assertEqual(vault.get("[IP_ADDRESS_1]"), "192.168.1.50")
        self.assertEqual(vault.get("[BANK_ACCOUNT_1]"), "9876543210")
        self.assertEqual(vault.get("[PHONE_NUMBER_1]"), "9876543211")

        restored = reverse_scrub(clean, vault)
        self.assertEqual(restored, prompt)

    def test_ipv6_address_redacted(self):
        ipv6 = "2001:0db8:85a3:0000:0000:8a2e:0370:7334"
        prompt = f"Production cluster IPv6 is {ipv6}"
        clean, vault = scrub_sensitive_data(prompt)

        self.assertNotIn(ipv6, clean)
        self.assertIn("[IP_ADDRESS_1]", clean)
        self.assertEqual(vault.get("[IP_ADDRESS_1]"), ipv6)

        restored = reverse_scrub(clean, vault)
        self.assertEqual(restored, prompt)

    def test_contextual_banking_keywords(self):
        prompts_and_nums = [
            ("Transfer funds to acc 1234567890 immediately", "1234567890"),
            ("My savings ac no is 5544332211 for deposit", "5544332211"),
            ("Bank wire routing account 4455667788", "4455667788"),
        ]
        for p, num in prompts_and_nums:
            clean, vault = scrub_sensitive_data(p)
            self.assertNotIn(num, clean)
            self.assertIn("[BANK_ACCOUNT_1]", clean)
            self.assertEqual(vault.get("[BANK_ACCOUNT_1]"), num)

    def test_contextual_phone_keywords(self):
        prompts_and_nums = [
            ("Reach me at mobile 9876543210 today", "9876543210"),
            ("Whatsapp me at 9988776655 for confirmation", "9988776655"),
            ("Dial tel: 9876543211", "9876543211"),
        ]
        for p, num in prompts_and_nums:
            clean, vault = scrub_sensitive_data(p)
            self.assertNotIn(num, clean)
            self.assertIn("[PHONE_NUMBER_1]", clean)
            self.assertEqual(vault.get("[PHONE_NUMBER_1]"), num)

    def test_presidio_graceful_fallback(self):
        from sentinel_cli.scrubber import get_presidio_analyzer
        # Should execute safely without throwing or hanging
        analyzer = get_presidio_analyzer()
        # When model weights are not pre-downloaded, it returns None
        # and falls back cleanly to internal recognizers
        self.assertTrue(analyzer is None or hasattr(analyzer, "analyze"))

    def test_tui_redaction_integration(self):
        import asyncio
        from sentinel_cli.tui import KaavalanTUIApp

        async def run_pilot():
            app = KaavalanTUIApp()
            async with app.run_test() as pilot:
                await pilot.pause()
                raw_secret = "AQ." + "FakeExampleGeminiKeyForUnitTestsOnly0123456789"
                app.process_prompt(f"Use key {raw_secret} for query")
                await pilot.pause()
                self.assertEqual(app.session_secrets["total"], 1)
                self.assertEqual(app.session_secrets["api_key"], 1)

                # Test IP & Bank account in TUI
                app.process_prompt("My server is 192.168.1.50, bank account is 9876543210, call 9876543211")
                await pilot.pause()
                self.assertEqual(app.session_secrets["ip_address"], 1)
                self.assertEqual(app.session_secrets["financial"], 1)
                self.assertEqual(app.session_secrets["pii"], 1)
                self.assertEqual(app.session_secrets["total"], 4)

        asyncio.run(run_pilot())


if __name__ == "__main__":
    unittest.main()
