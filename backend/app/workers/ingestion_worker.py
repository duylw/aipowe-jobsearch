import time
import logging
from app.services.ingestion_service import IngestionService

logger = logging.getLogger("ingestion_worker")


def run_ingestion_worker(batch_size: int = 50, interval_seconds: int = 10, run_once: bool = True) -> int:
    """
    Background worker loop processing pending raw scraped documents from MongoDB.
    """
    ingestion_service = IngestionService()
    logger.info("Starting Ingestion Worker Pipeline...")
    total_processed = 0

    while True:
        processed = ingestion_service.process_all_pending(limit=batch_size)
        if processed > 0:
            total_processed += processed
            logger.info(f"Ingested and synchronized {processed} documents from MongoDB.")
        
        if run_once:
            break

        time.sleep(interval_seconds)

    return total_processed


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_ingestion_worker(run_once=True)
