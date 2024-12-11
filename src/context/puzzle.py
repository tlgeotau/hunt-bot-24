from typing import List
from src.models.puzzle import Puzzle
from src.queries.puzzle import get_puzzles, get_completed_puzzles


NUMBER_OF_FEEDERS = {"R1": 8, "R2": 7}

# TODO fix
# the meat of the context. given a puzzle and a list of completed puzzle, determine if the puzzle is accessible yet
# current logic:
# all puzzles in a round are unlocked if the previous meta is completed (UTS is unlocked by default)
# order is UTS -> USYD -> UNSW
# solver must have solved all feeders to get the meta
# all meta solved to get the metameta
def can_access_puzzle_context(puzzle: Puzzle, completed_puzzles: List[Puzzle]) -> bool:
    score = len(completed_puzzles)

    reqs = {
        "R1-01": 0,
        "R1-02": 0,
        "R1-03": 0,
        "R1-04": 0,
        "R1-05": 1,
        "R1-06": 2,
        "R1-07": 3,
        "R1-08": 5,
        "R1-M": 8,
        "R2-01": 9,
        "R2-02": 9,
        "R2-03": 9,
        "R2-04": 10,
        "R2-05": 11,
        "R2-06": 12,
        "R2-07": 13,
        "R2-M": 16
    }

    if score >= reqs[puzzle.puzzle_id]:
        return True
    else:
        return False


async def can_access_puzzle(puzzle: Puzzle, team_name: str) -> bool:
    return can_access_puzzle_context(puzzle, await get_completed_puzzles(team_name))


async def get_accessible_puzzles(team_name: str) -> List[Puzzle]:
    puzzles = await get_puzzles()
    completed_puzzles = await get_completed_puzzles(team_name)
    return sorted(
        [
            puzzle
            for puzzle in puzzles
            if can_access_puzzle_context(puzzle, completed_puzzles)
        ],
        key=lambda p: (
            p.uni != "R1",
            p.uni != "R2",
            p.puzzle_id,
        ),
    )
