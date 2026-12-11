# Fictional banking reconciliation

A small source-free DatasetSpec: four accounts and 24 transactions, seed `2027`.
No database, provider, source profile, real account numbers or customer data is
used. Requires the installed package and its normal YAML/CSV support.

```sh
python examples/banking/run.py /tmp/fictional-banking
python examples/banking/run.py /tmp/fictional-banking --verify-only
```

Use a new output directory. Successful output is only a count summary:
`{"accounts": 4, "reconciled": true, "transactions": 24}`. Failure exits with
code 2 and a value-free message. Existing output is never overwritten by the
example. The ordinary bundle contains CSV files, the saved specification,
manifest and standard validation reports. Verification reads saved rows against
this example's fixed source-free spec, rather than trusting a replacement spec
inside the bundle.

`amount` is a signed posting in one unnamed fictional currency: positive credits
and negative debits. Zero is permitted as a no-op posting. Each amount is an exact
DECIMAL with two fractional digits in [-10.00, 10.00]. Opening balances are in
[1000.00, 2000.00]. Even if all 24 postings belong to one account and have the same
sign, closing balances stay in [760.00, 2240.00]. These are example bounds, not
limits inferred from real accounts. Identifiers are synthetic integer keys,
not bank routing, card or account numbers.

The structured spec declares confirmed foreign keys, per-account aggregate
mapping and a closing-balance formula. Embedded business rules check the formula,
nonnegative closing balances, foreign keys and fixed transaction count. The
runner independently reconciles decoded saved rows with Python `Decimal`:

```text
net_change(account) = sum(transaction.amount for that account)
closing_balance(account) = opening_balance(account) + net_change(account)
```

Accounts without postings have zero net change. The example uses the ordinary
serial generator; it does not claim streaming relational support. Both credits
and debits occur with the fixed seed. Tests verify identical CSV bytes on repeat
and reject five saved-row corruption cases without writing corrupt fixtures to
the repository.

This is an end-of-period balance exercise, not double-entry accounting, paired
transfers, chronological running balances, overdraft approval, FX, interest,
regulatory compliance or real bank integration. It does not establish a pilot,
production capacity or financial correctness outside these stated invariants.
