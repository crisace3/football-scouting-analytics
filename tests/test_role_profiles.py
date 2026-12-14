from src.role_profiles import POSITIONS, get_role_profile, get_roles


def test_every_position_has_at_least_one_role():
    for position in POSITIONS:
        assert get_roles(position)


def test_all_role_weights_sum_to_100():
    for position in POSITIONS:
        for role in get_roles(position):
            profile = get_role_profile(position, role)
            assert sum(item["weight"] for item in profile["criteria"]) == 100


def test_unknown_position_raises():
    import pytest
    with pytest.raises(KeyError):
        get_roles("XYZ")


def test_role_profile_contains_observable_criteria():
    profile = get_role_profile("DFC", "Central constructor")
    assert profile["criteria"]
    assert all(item["criterion"] and item["description"] for item in profile["criteria"])
