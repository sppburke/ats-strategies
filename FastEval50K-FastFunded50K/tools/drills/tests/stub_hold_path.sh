# Source only for synthetic HOLD records in a disposable test case.
# Change the input basename alone so the tests never create a real authorization.
[[ ${DRILL_TEST_MODE:-} = offline && -d "$TD" ]] || exit 2
mkdir "$TD/hold-kit" || exit 2
cp "$D"/*.sh "$D"/*.py "$TD/hold-kit/" || exit 2
D="$TD/hold-kit"
sed -i 's/"owner_extra_hold\.ok"/"allowance.fixture"/' "$D/hold_request.py" || exit 2
sed -i 's/"owner_extra_hold\.decision\.txt"/"decision.fixture"/' "$D/hold_request.py" || exit 2
