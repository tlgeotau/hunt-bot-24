from datetime import datetime
from typing import List
import psycopg
from psycopg.rows import class_row, dict_row

from src.config import config
from src.models.challenge import Challenge
from src.models.team import Team

from src.queries.team import get_team

DATABASE_URL = config["DATABASE_URL"]


async def get_challenge(challenge_id: str) -> Challenge:
    async with await psycopg.AsyncConnection.connect(DATABASE_URL) as aconn:
        async with aconn.cursor(row_factory=class_row(Challenge)) as acur:
            await acur.execute(
                "SELECT * FROM public.challenges WHERE challenge_id = %s", (challenge_id,)
            )
            return await acur.fetchone()


async def get_challenges() -> List[Challenge]:
    async with await psycopg.AsyncConnection.connect(DATABASE_URL) as aconn:
        async with aconn.cursor(row_factory=class_row(Challenge)) as acur:
            await acur.execute("SELECT * FROM public.challenges")
            return await acur.fetchall()


async def get_all_challenges() -> List[Challenge]:
    aconn = await psycopg.AsyncConnection.connect(DATABASE_URL)
    acur = aconn.cursor(row_factory=class_row(Challenge))

    await acur.execute(
        """
        SELECT * FROM public.challenges as p
        ORDER BY p.challenge_id ASC
        """
    )

    challenges = await acur.fetchall()

    await acur.close()
    await aconn.close()

    return challenges

async def create_challenge(
    challenge_id: str,
    challenge_name: str,
    challenge_definition: str

):
    async with await psycopg.AsyncConnection.connect(DATABASE_URL) as aconn:
        async with aconn.cursor() as acur:
            await acur.execute(
                """ 
                INSERT INTO public.challenges 
                (challenge_id, challenge_name, challenge_definition)
                VALUES (%s, %s, %s)
                """,
                (
                    challenge_id,
                    challenge_name,
                    challenge_definition
                ),
            )


async def delete_challenge(challenge_id: str):
    aconn = await psycopg.AsyncConnection.connect(DATABASE_URL)
    acur = aconn.cursor()

    # check existence of challenge
    if not await get_challenge(challenge_id):
        return False

    await acur.execute(
        """
        DELETE FROM public.challenges as p
        WHERE p.challenge_id = %s
        """,
        (challenge_id,),
    )

    await aconn.commit()
    await acur.close()
    await aconn.close()

    return True

async def get_challenges_with_status(team_name: str, status: str):
    assert status in ['accepted', 'rejected', 'unmarked']
    async with await psycopg.AsyncConnection.connect(DATABASE_URL) as aconn:
        async with aconn.cursor(row_factory=class_row(Challenge)) as acur:
            await acur.execute(
                """
                SELECT c.challenge_id, c.challenge_name, c.challenge_definition
                FROM public.challenges AS c
                INNER JOIN public.challenge_submissions AS s
                ON c.challenge_id = s.challenge_id
                WHERE s.submission_is_marked = %s AND s.team_name = %s
                """,
                (status, team_name),
            )
            return await acur.fetchall()
        
async def update_challenge_status(team_name: str, challenge_id: str, new_status: str):
    aconn = await psycopg.AsyncConnection.connect(DATABASE_URL)
    acur = aconn.cursor()

    # this should never run since the team name should always be
    # valid when calling this function
    if not await get_team(team_name):
        return False
    assert new_status in ['accepted', 'rejected']
    await acur.execute(
        """
        UPDATE public.challenge_submissions
        SET submission_is_marked = %s
        WHERE team_name = %s AND challenge_id = %s AND submission_is_marked = 'unmarked'
        """,
        (new_status, team_name, challenge_id),
    )

    await aconn.commit()
    await acur.close()
    await aconn.close()

async def create_challenge_submission(
    challenge_id: str,
    team_name: str,
    submission_time: datetime,
    submission_answer: str
):
    async with await psycopg.AsyncConnection.connect(DATABASE_URL) as aconn:
        async with aconn.cursor() as acur:
            await acur.execute(
                """ 
                INSERT INTO public.challenge_submissions 
                (challenge_id, team_name, submission_time, submission_answer, submission_is_marked)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    challenge_id,
                    team_name,
                    submission_time,
                    submission_answer,
                    'unmarked'
                ),
            )