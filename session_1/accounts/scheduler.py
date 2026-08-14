# Runs the rule engine on a schedule in the background
import logging
import threading
import time

import schedule

logger = logging.getLogger(__name__)


def run_scheduler():
    """Check if rule engine is enabled and run it if so.

    Called every ten seconds by the background loop. We look up the
    rule_engine toggle in the database first; if it's switched off we
    quietly do nothing, and if it's on we run the engine and log how
    many new alerts came out. Errors are caught and logged rather than
    letting the thread die.
    """
    from .models import ConfigSetting
    from .rule_engine import run_rule_engine

    setting = ConfigSetting.objects.filter(key='rule_engine').first()
    if setting and setting.value:
        try:
            count = run_rule_engine()
            if count:
                logger.info(f"Rule engine — {count} new alerts")
        except Exception as e:
            logger.error(f"Rule engine error: {e}")


def start():
    """Start the background scheduler thread that runs every 10 seconds.

    Sets up the schedule, then spins up a daemon thread that keeps
    checking for due jobs once a second. Using a daemon thread means
    it never blocks the app from shutting down cleanly.
    """
    schedule.every(10).seconds.do(run_scheduler)

    def loop():
        # Run pending jobs once a second, forever
        logger.info("Scheduler started (every 10s)")
        while True:
            schedule.run_pending()
            time.sleep(1)

    # Spin the loop up in a daemon thread so it never blocks shutdown
    t = threading.Thread(target=loop, daemon=True)
    t.start()
