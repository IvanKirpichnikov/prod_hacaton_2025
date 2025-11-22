import logging
from collections.abc import Sequence

from requests import Session

from dataset.data_structures import DataSetLine

logger = logging.getLogger(__name__)


def upload_key_kills(
    dataset: Sequence[DataSetLine],
    upload_endpoint: str,
    max_upload_count: int | None = None
) -> None:
    session = Session()

    key_skills = []
    for count, line in enumerate(dataset):
        if max_upload_count is not None and count >= max_upload_count:
            break

        key_skills.extend(line.key_skills)

        logger.info("Upload skills %r", key_skills)
        response = session.post(
            upload_endpoint,
            json={
                "key_skills": key_skills
            }
        )
        if response.status_code != 200:
            logger.warning("Doesn't upload skills. Status code %r", response.status_code)
        else:
            logger.info("Upload skills %r. Status code %r", key_skills, response.status_code)

        key_skills = []
