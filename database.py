

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-d288f3a770ea4052a6e6334e7840e79a-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEwNjMyMzcsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhZmE0LTMyMDEtN2I1OC1hYWEwLWYzMTY0YmU0NDQ3NCJdfSwicnciOnsibnMiOlsiMDE5ZWFmYTQtMzIwMS03YjU4LWFhYTAtZjMxNjRiZTQ0NDc0Il19fSwicmlkIjoiNTUxZjAyYjAtZWNkMC00ODljLWEwNTItNWE5ODJjZjg3NjNjIn0.atiPPT7WG3GtVhygApTSC_eIL9pawUjkQ1XZ_2lm_Yyuc0379Fwokv32Ha3uQdQlBj0aUiJ6qweqzXrZ10s1BA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

