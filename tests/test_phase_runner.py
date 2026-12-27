import logging
from unittest.mock import Mock

import pytest

from src.phase_runner import count_records, run_steps


@pytest.mark.parametrize("outcome, expected", [(2, 2), (RuntimeError("validation failed"), 1)])
def test_failed_validation_blocks_publication(outcome, expected, caplog):
    publish = Mock()
    check = Mock(side_effect=[outcome])
    steps = [("prepare", lambda: None), ("validation", check), ("publish", publish)]
    assert run_steps(2, steps, logging.getLogger("phase")) == expected
    check.assert_called_once()
    publish.assert_not_called()
    assert "validation" in caplog.text


def test_none_and_zero_are_success():
    done = Mock(return_value=0)
    assert run_steps(4, [("prepare", lambda: None), ("finish", done)], logging.getLogger()) == 0
    done.assert_called_once()


def test_logical_record_count(tmp_path):
    path = tmp_path / "fixture.csv"
    path.write_text('id,detail\n1,"one\ntwo"\n2,three\n')
    assert count_records(path) == 2
