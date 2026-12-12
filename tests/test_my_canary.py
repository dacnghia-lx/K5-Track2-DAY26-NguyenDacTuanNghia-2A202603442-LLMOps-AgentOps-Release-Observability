from lab.canary import StickyRouter


def test_ramp_preserves_assignment_until_ticket_closes():
    router = StickyRouter()
    assert router.assign("open") == "stable"
    router.set_percent(100)
    assert router.assign("open") == "stable"
    router.end_session("open")
    assert router.assign("open") == "canary"


def test_abort_drains_only_live_canaries_and_stops_new_assignments():
    router = StickyRouter()
    router.assign("stable")
    router.set_percent(100)
    for ticket in ("z", "closed", "a"):
        assert router.assign(ticket) == "canary"
    router.end_session("closed")
    assert router.abort() == ["a", "z"]
    assert router.canary_percent == 0
    router.set_percent(100)
    assert router.assign("new") == "stable"
    assert router.assign("a") == "canary"
