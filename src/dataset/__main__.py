import json
import logging
import urllib.parse
from collections.abc import Sequence
from pathlib import Path
from typing import Final

from adaptix import DebugTrail, NameStyle, Retort, name_mapping

from dataset.data_structures import DataSetLine, Salary
from dataset.upload_key_skills import upload_key_kills

DATASET_PATH: Final = Path("hh_ru_vacancies.jsonlines")
BASE_URL: Final = "https://team-39-alpha-gm5qjkou.hack.prodcontest.ru"
UPLOAD_KEY_SKILLS: Final = urllib.parse.urljoin(BASE_URL, "key_skills")

logger = logging.getLogger(__name__)


def parse_dataset(file_path: Path) -> Sequence[DataSetLine]:
    retort = Retort(
        recipe=[
            name_mapping(Salary, name_style=NameStyle.CAMEL),
        ],
        debug_trail=DebugTrail.DISABLE,
        strict_coercion=False,
    )

    raw_lines = []
    with file_path.open("r", encoding="utf-8") as f:
        raw_lines = map(json.loads, f.readlines())

    return retort.load(raw_lines, Sequence[DataSetLine])


def main() -> None:
    logging.basicConfig(level=logging.INFO)

    logger.info("Parsing dataset...")

    dataset = parse_dataset(DATASET_PATH)

    upload_key_kills(dataset, UPLOAD_KEY_SKILLS)

    logger.info("finished script")


if __name__ == "__main__":
    main()
