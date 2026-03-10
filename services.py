from datetime import datetime
from sqlalchemy import text
from database import engine
from models import STATUS_TRANSITIONS


def ingest_event(customer_id: int, event_type: str):

    event_time = datetime.utcnow()

    with engine.begin() as conn:

        conn.execute(text("""
        INSERT INTO customer_events (customer_id,event_type,event_time)
        VALUES (:cid,:etype,:etime)
        """),{
            "cid":customer_id,
            "etype":event_type,
            "etime":event_time
        })

        new_status = STATUS_TRANSITIONS[event_type]

        if event_type == "signup":

            conn.execute(text("""
            INSERT OR IGNORE INTO customers
            VALUES (:cid,:signup,:status)
            """),{
                "cid":customer_id,
                "signup":event_time,
                "status":new_status
            })

        else:

            conn.execute(text("""
            UPDATE customers
            SET current_status=:status
            WHERE customer_id=:cid
            """),{
                "status":new_status,
                "cid":customer_id
            })

        update_summary(conn,customer_id,event_type,event_time)


def update_summary(conn,customer_id,event_type,event_time):

    conn.execute(text("""
    INSERT OR IGNORE INTO lifecycle_summary (customer_id)
    VALUES (:cid)
    """),{"cid":customer_id})

    if event_type == "signup":

        conn.execute(text("""
        UPDATE lifecycle_summary
        SET signup_date=:time
        WHERE customer_id=:cid
        """),{"time":event_time,"cid":customer_id})

    elif event_type == "activation":

        conn.execute(text("""
        UPDATE lifecycle_summary
        SET activation_date=:time
        WHERE customer_id=:cid
        """),{"time":event_time,"cid":customer_id})

    elif event_type == "churn":

        conn.execute(text("""
        UPDATE lifecycle_summary
        SET churn_date=:time
        WHERE customer_id=:cid
        """),{"time":event_time,"cid":customer_id})