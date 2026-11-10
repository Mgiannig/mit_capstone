import pytest

from uld_planner.config import load_aircraft, load_blueberry_types, load_ulds
from uld_planner.data.loader import DATA_DIR
from uld_planner.models import BoxType


@pytest.fixture(scope="session")
def ulds():
    return load_ulds()


@pytest.fixture(scope="session")
def aircraft():
    return load_aircraft("b767-300f")


@pytest.fixture(scope="session")
def berries():
    return load_blueberry_types()


@pytest.fixture
def flower_types():
    # The three most shipped dimensioned aliases, at the average density of 137.4 kg/m3.
    def box(i, l, w, h, fbe):
        return BoxType(i, l, w, h, 137.4 * l * w * h / 1e6, fbe=fbe, name=i)

    return {
        "F": box("F", 70, 50, 20, 1.0),
        "H": box("H", 70, 50, 13, 0.5),
        "Q": box("Q", 62, 26, 20, 0.25),
    }


def sponsor_data_available() -> bool:
    return all((DATA_DIR / f).exists() for f in ("flight_list.xlsx", "awb_detail.xlsx", "shipment_detail.xlsx"))


needs_data = pytest.mark.skipif(not sponsor_data_available(), reason="sponsor workbooks not found")


@pytest.fixture(scope="session")
def raw():
    if not sponsor_data_available():
        pytest.skip("sponsor workbooks not found")
    from uld_planner.data.loader import load_raw

    return load_raw()
