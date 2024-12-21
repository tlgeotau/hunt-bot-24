import psycopg
from src.config import config

DATABASE_URL = config["DATABASE_URL"]

def get_all_submissions():
    conn = psycopg.connect(DATABASE_URL)
    cur = conn.cursor()

    query = '''
        SELECT * FROM public.submissions
    '''

    outputquery = "COPY ({0}) TO STDOUT WITH CSV HEADER".format(query)

    with open('submissions.csv', 'w') as f:
        cur.copy_expert(outputquery, f)

    conn.close()

def get_all_challenge_submissions():
    conn = psycopg.connect(DATABASE_URL)
    cur = conn.cursor()

    query = '''
        SELECT * FROM public.challenge_submissions
    '''

    outputquery = "COPY ({0}) TO STDOUT WITH CSV HEADER".format(query)

    with open('challenge_submissions.csv', 'w') as f:
        cur.copy_expert(outputquery, f)

    conn.close()

def get_all_teams():
    conn = psycopg.connect(DATABASE_URL)
    cur = conn.cursor()

    query = '''
        SELECT * FROM public.teams
    '''

    outputquery = "COPY ({0}) TO STDOUT WITH CSV HEADER".format(query)

    with open('submissions.csv', 'w') as f:
        cur.copy_expert(outputquery, f)

    conn.close()


get_all_challenge_submissions()
get_all_submissions()
get_all_teams()