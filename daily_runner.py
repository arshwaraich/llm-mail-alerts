#!/usr/bin/env python3
"""
Daily Question Runner
Runs a list of questions through the QuestionAnswerer and sends email notifications.
Designed to be run daily via cron job.
"""

import json
import sys
from datetime import datetime
from typing import List, Dict
from question_answerer import QuestionAnswerer, load_config
from mail_utility import MailSender


class DailyRunner:
    """Run daily questions and send email notifications."""

    def __init__(self, config_path: str = "config.json"):
        """
        Initialize the daily runner.

        Args:
            config_path: Path to config.json
        """
        self.config = load_config(config_path)
        self.config_path = config_path
        self.qa = QuestionAnswerer(
            groq_api_key=self.config.get("groq_api_key", ""),
            fetch_urls=True,
            max_urls=3
        )
        self.mailer = MailSender(
            email=self.config.get("email", ""),
            app_password=self.config.get("app_password", ""),
            smtp_server=self.config.get("smtp_server", "smtp.mail.me.com"),
            smtp_port=self.config.get("smtp_port", 587)
        )

    def load_questions(self) -> List[Dict]:
        """Load questions from config."""
        return self.config.get("questions", [])

    def should_notify(self, answer: str, notify_on: str) -> bool:
        """
        Determine if notification should be sent based on answer and notify_on setting.

        Args:
            answer: The boolean answer ("yes", "no", "error")
            notify_on: When to notify ("yes", "no", "always")

        Returns:
            True if notification should be sent
        """
        if notify_on == "always":
            return True
        elif notify_on == "yes":
            return answer == "yes"
        elif notify_on == "no":
            return answer == "no"
        return False

    def run(self, verbose: bool = True) -> Dict[str, any]:
        """
        Run all enabled questions and send notifications.

        Args:
            verbose: Print detailed output

        Returns:
            Summary statistics
        """
        questions = self.load_questions()

        if not questions:
            print("No questions to process.")
            return {"total": 0, "processed": 0, "notified": 0}

        stats = {
            "total": len(questions),
            "enabled": 0,
            "processed": 0,
            "notified": 0,
            "errors": 0,
            "results": []
        }

        print(f"\n{'='*70}")
        print(f"Daily Question Runner - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*70}\n")

        for i, q in enumerate(questions, 1):
            question_text = q.get("question", "")
            enabled = q.get("enabled", True)
            notify_on = q.get("notify_on", "yes")

            if not enabled:
                if verbose:
                    print(f"[{i}/{stats['total']}] SKIPPED (disabled): {question_text[:60]}...")
                continue

            stats["enabled"] += 1

            try:
                if verbose:
                    print(f"\n[{i}/{stats['total']}] Processing: {question_text}")
                    print("-" * 70)

                # Get answer
                answer = self.qa.answer_question(question_text)
                boolean_answer = answer.get("boolean_answer", "error")
                reasoning = answer.get("reasoning", "No reasoning provided")

                stats["processed"] += 1

                if verbose:
                    print(f"Answer: {boolean_answer.upper()}")
                    print(f"Reasoning: {reasoning[:150]}..." if len(reasoning) > 150 else f"Reasoning: {reasoning}")

                # Check if we should send notification
                if self.should_notify(boolean_answer, notify_on):
                    subject = f"Daily Alert: {question_text[:50]}..."

                    body = f"""Daily Question Alert

Question: {question_text}

Answer: {boolean_answer.upper()}

Reasoning:
{reasoning}

---
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Sent by DailyRunner
"""

                    if verbose:
                        print(f"\nSending email notification...")

                    success = self.mailer.send(
                        to=self.config.get("email", ""),
                        subject=subject,
                        body=body
                    )

                    if success:
                        stats["notified"] += 1
                        if verbose:
                            print(f"Email sent successfully!")
                    else:
                        if verbose:
                            print(f"Failed to send email.")
                else:
                    if verbose:
                        print(f"\nNo notification sent (answer='{boolean_answer}', notify_on='{notify_on}')")

                # Store result
                stats["results"].append({
                    "question": question_text,
                    "answer": boolean_answer,
                    "notified": self.should_notify(boolean_answer, notify_on)
                })

            except Exception as e:
                stats["errors"] += 1
                print(f"\nERROR processing question: {e}")
                stats["results"].append({
                    "question": question_text,
                    "answer": "error",
                    "error": str(e),
                    "notified": False
                })

        # Print summary
        print(f"\n{'='*70}")
        print(f"SUMMARY")
        print(f"{'='*70}")
        print(f"Total questions: {stats['total']}")
        print(f"Enabled: {stats['enabled']}")
        print(f"Processed: {stats['processed']}")
        print(f"Notifications sent: {stats['notified']}")
        print(f"Errors: {stats['errors']}")
        print(f"{'='*70}\n")

        return stats


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Daily Question Runner")
    parser.add_argument(
        "--config",
        default="config.json",
        help="Path to config.json (default: config.json)"
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Run in quiet mode (minimal output)"
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Test mode - process questions but don't send emails"
    )

    args = parser.parse_args()

    try:
        runner = DailyRunner(config_path=args.config)

        # Run the questions
        stats = runner.run(verbose=not args.quiet)

        # Exit with appropriate code
        if stats["errors"] > 0:
            sys.exit(1)
        else:
            sys.exit(0)

    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
