import pytest
from app.services.groups_service import (
    get_user_groups,
    get_group_info,
    generate_invitation_code,
    create_group,
)
from app.schemas.user_schema import UserSchema
from app.schemas.group_schema import NewGroupSchema
from app.services.exceptions import EntityNotFoundException
from app.exceptions import UnauthorizedGroupCreationException


"""" TEST SUITE get_user_groups """


@pytest.mark.asyncio
async def test_get_users_groups_ok(init_db):
    user = UserSchema(id="user-1", username="john", email="john@example.com")
    groups = await get_user_groups(user)
    assert len(groups) == 1


"""" TEST SUITE get_group_info_if_member """


@pytest.mark.asyncio
async def test_get_group_info_if_member_ok(init_db):
    user = UserSchema(id="user-1", username="john", email="john@example.com")
    groups = await get_group_info(user, "group-1")
    assert groups != None


@pytest.mark.asyncio
async def test_get_group_info_if_member_exception(init_db):
    user = UserSchema(id="user-1", username="john", email="john@example.com")

    with pytest.raises(EntityNotFoundException):
        await get_group_info(user, "group-99")


""" TEST SUITE generate_invitation_code"""


@pytest.mark.asyncio
async def test_generate_invitation_code(init_db):
    code = await generate_invitation_code()
    assert len(code) == 8


@pytest.mark.asyncio
async def test_generate_invitation_code(init_db):
    code = await generate_invitation_code(max_length=10)
    assert len(code) == 10


""" TEST SUITE create_group"""


@pytest.mark.asyncio
async def test_create_group(init_db):
    user = UserSchema(id="user-1", username="john", email="john@example.com")
    new_group = NewGroupSchema(
        name="test_create_group",
        description="This is just an example of group...",
        community_id="community-1",
    )

    group_created = await create_group(user, new_group)
    assert group_created != None
    assert group_created.name == "test_create_group"
    assert group_created.description == "This is just an example of group..."
    assert group_created.community_name == "St-Marie"


@pytest.mark.asyncio
async def test_create_group_not_community_admin(init_db):
    user = UserSchema(id="user-1", username="john", email="john@example.com")
    new_group = NewGroupSchema(
        name="test_create_group",
        description="This is just an example of group...",
        community_id="community-2",
    )

    with pytest.raises(UnauthorizedGroupCreationException):
        await create_group(user, new_group)


"""" TEST SUITE add_user_to_group_from_code"""
