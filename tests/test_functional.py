import pytest
from src.manager import Manager
from src.models import Parameters, Bill
from src.models import Transfer


def make_manager_with_transfers(amounts, year=2025, month=1):
    manager = Manager(Parameters())
    manager.transfers = [
        Transfer(amount_pln=a, date=f'{year}-{month:02d}-05',
                 settlement_year=year, settlement_month=month, tenant='tenant-1')
        for a in amounts
    ]
    return manager


def test_tax_is_income_times_rate_rounded_to_full_zloty():
    assert make_manager_with_transfers([1000, 1000, 1000]).get_tax(2025, 1, 0.085) == 255
    assert make_manager_with_transfers([1001]).get_tax(2025, 1, 0.085) == 85  


def test_tax_counts_only_requested_month_and_year():
    manager = make_manager_with_transfers([1000])
    manager.transfers += make_manager_with_transfers([5000], month=2).transfers
    manager.transfers += make_manager_with_transfers([7000], year=2024).transfers
    assert manager.get_tax(2025, 1, 0.1) == 100


def test_tax_is_zero_when_no_transfers():
    assert make_manager_with_transfers([]).get_tax(2025, 1, 0.085) == 0


def test_tax_rejects_invalid_month():
    with pytest.raises(ValueError):
        Manager(Parameters()).get_tax(2025, 13, 0.085)





def test_sum_of_tenants_due_equals_apartment_costs():
    manager = Manager(Parameters())

    settlement = manager.get_settlement('apart-polanka', 2025, 1)
    tenants_settlements = manager.create_tenants_settlements(settlement)

    total = sum(ts.total_due_pln for ts in tenants_settlements)
    assert total == pytest.approx(manager.get_apartment_costs('apart-polanka', 2025, 1))


def test_money_does_not_vanish_when_cost_not_divisible_by_tenants():
    manager = Manager(Parameters())
    manager.bills = [Bill(apartment='apart-polanka', date_due='2025-02-15',
                          settlement_year=2025, settlement_month=1,
                          amount_pln=1000.0, type='rent')]

    settlement = manager.get_settlement('apart-polanka', 2025, 1)
    tenants_settlements = manager.create_tenants_settlements(settlement)

    assert sum(ts.total_due_pln for ts in tenants_settlements) == pytest.approx(1000.0)