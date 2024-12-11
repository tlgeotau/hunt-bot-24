import asyncio
import psycopg

from src.config import config
from src.models.puzzle import Puzzle
from src.models.team import Team


DATABASE_URL = config["DATABASE_URL"]


async def seed_puzzles():
    sample_puzzles = [
        Puzzle("R1-01", "UTS Puz1", "a", "skelly", "tiny.cc/puz", "R1"),
        Puzzle("R1-02", "UTS Puz2", "b", "skelly", "tiny.cc/puz", "R1"),
        Puzzle("R1-03", "UTS Puz3", "c", "skelly", "tiny.cc/puz", "R1"),
        Puzzle("R1-04", "UTS Puz4", "d", "skelly", "tiny.cc/puz", "R1"),
        Puzzle("R1-05", "UTS PuzM", "e", "skelly", "tiny.cc/puz", "R1"),
        Puzzle("R1-06", "USYD Puz1", "f", "simon", "tiny.cc/puz", "R1"),
        Puzzle("R1-07", "USYD Puz2", "g", "simon", "tiny.cc/puz", "R1"),
        Puzzle("R1-08", "USYD Puz3", "h", "simon", "tiny.cc/puz", "R1"),
        Puzzle("R1-M", "UNSW PuzM", "i", "timothy", "tiny.cc/puz", "R1"),
        Puzzle("R2-01", "USYD Puz4", "j", "simon", "tiny.cc/puz", "R2"),
        Puzzle("R2-02", "USYD Puz5", "k", "simon", "tiny.cc/puz", "R2"),
        Puzzle("R2-03", "USYD Puz6", "l", "simon", "tiny.cc/puz", "R2"),
        Puzzle("R2-04", "USYD PuzM", "m", "simon", "tiny.cc/puz", "R2"),
        Puzzle("R2-05", "UNSW Puz1", "n", "timothy", "tiny.cc/puz", "R2"),
        Puzzle("R2-06", "UNSW Puz2", "o", "timothy", "tiny.cc/puz", "R2"),
        Puzzle("R2-07", "UNSW Puz3", "p", "timothy", "tiny.cc/puz", "R2"),
        Puzzle("R2-M", "UNSW Puz4", "q", "timothy", "tiny.cc/puz", "R2"),
        
    ]

    sample_teams = [
        Team(
            team_name="team 1",
            category_channel_id=1,
            voice_channel_id=1,
            text_channel_id=1,
            team_role_id=1,
            puzzle_solved=1,
            hints_used=0,
        ),
        Team(
            team_name="team 2",
            category_channel_id=1,
            voice_channel_id=1,
            text_channel_id=1,
            team_role_id=1,
            puzzle_solved=1,
            hints_used=0,
        ),
        Team(
            team_name="team aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            category_channel_id=1,
            voice_channel_id=1,
            text_channel_id=1,
            team_role_id=1,
            puzzle_solved=0,
            hints_used=0,
        ),
    ]

    async with await psycopg.AsyncConnection.connect(DATABASE_URL) as aconn:
        async with aconn.cursor() as acur:
            for puzzle in sample_puzzles:
                await acur.execute(
                    """
                    INSERT INTO public.puzzles
                    (puzzle_id, puzzle_name, puzzle_answer, puzzle_author, puzzle_link, uni)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT(puzzle_id) 
                    DO UPDATE SET 
                      puzzle_name = EXCLUDED.puzzle_name,
                      puzzle_answer = EXCLUDED.puzzle_answer,
                      puzzle_author = EXCLUDED.puzzle_author,
                      puzzle_link = EXCLUDED.puzzle_link,
                      uni = EXCLUDED.uni
                    """,
                    (
                        puzzle.puzzle_id,
                        puzzle.puzzle_name,
                        puzzle.puzzle_answer,
                        puzzle.puzzle_author,
                        puzzle.puzzle_link,
                        puzzle.uni,
                    ),
                )
            for team in sample_teams:
                await acur.execute(
                    """
                    INSERT INTO public.teams
                    (team_name, category_channel_id, voice_channel_id, text_channel_id, team_role_id)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        team.team_name,
                        team.category_channel_id,
                        team.voice_channel_id,
                        team.text_channel_id,
                        team.team_role_id,
                    ),
                )


if __name__ == "__main__":
    asyncio.run(seed_puzzles())
