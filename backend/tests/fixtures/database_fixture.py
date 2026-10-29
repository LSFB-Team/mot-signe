import pytest
from app.database import SessionLocal, engine
from app.models import Base
from app.database import create_database
from app.dependencies import get_db
from app.models.user_model import User
from app.models.group_model import Group
from app.models.community_model import Community
from app.models import CommunityMembership
from app.models import GroupMembership
from app.models.word_model import Word
from app.models.sign_recording_model import SignRecording
from datetime import datetime


@pytest.fixture(scope="function")
def init_db():
    Base.metadata.drop_all(bind=engine)

    create_database()
    db = next(get_db())

    print("---------- CREATE DATABASE ----------")

    user_john = User(
        id="user-1",
        username="john",
        email="john@example.com",
        firstname="John",
        lastname="Smith",
        hashed_password="$2b$12$64oXHe4BKaqMSZSPIuvZEegEvAdAHbinI9LCwPFgi11tZec5wbbau",
    )
    db.add(user_john)

    community = Community(
        id="community-1",
        name="St-Marie",
        description="This is just an example of community...",
    )
    db.add(community)

    community2 = Community(
        id="community-2",
        name="Not Admin Community",
        description="This is just an example of community...",
    )
    db.add(community2)

    commu_membership = CommunityMembership(
        user_id=user_john.id, community_id=community.id, is_admin=True
    )
    db.add(commu_membership)

    commu_membership2 = CommunityMembership(
        user_id=user_john.id, community_id=community2.id, is_admin=False
    )
    db.add(commu_membership2)

    example_group_1 = Group(
        id="group-1",
        name="My First Group Ever!",
        description="This is just an example of group...",
        invitation_code="abcde",
        community_id=community.id,
    )
    db.add(example_group_1)

    example_group2 = Group(
        id="group-2",
        name="Another group !",
        description="You joined !",
        invitation_code="jerome",
        community_id=community.id,
    )
    db.add(example_group2)

    group_membership = GroupMembership(
        is_admin=True, user_id=user_john.id, group_id=example_group_1.id
    )
    db.add(group_membership)

    word = Word(word="Exemple", definition="This is just an example of word...")
    db.add(word)

    example_recording_1 = SignRecording(
        id="example-1",
        word=word.word,
        filename=f"example.webm",
        mime_type="video/webm",
        user_id=user_john.id,
        created_at=datetime.now(),
    )
    db.add(example_recording_1)

    user_steve = User(
        id="example-2",
        username="steve",
        email="steve@example.com",
        firstname="Steve",
        lastname="Smith",
        hashed_password="$2b$12$64oXHe4BKaqMSZSPIuvZEegEvAdAHbinI9LCwPFgi11tZec5wbbau",
    )
    db.add(user_steve)

    db.commit()

    yield
