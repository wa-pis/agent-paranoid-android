# Generation Contract Corrections

The baseline corrections below were introduced for `1.3.2`. They remain
relevant when regenerating older fixtures. The current-checkout changes are
listed separately and make no claim about a new published release.

## Changed Results

- Formula dependencies are computed before their consumers, regardless of list
  order. Cycles and multiple assignments to the same formula target fail early.
- Constraints and relationships marked `rejected` are ignored by generation and
  validation. Existing `inferred` rules in an explicitly supplied specification
  remain executable; the agent workflow still requires fingerprint approval.
  Remove or revise active aggregate mappings that depend on a rejected link;
  they fail validation instead of being silently skipped.
- Nullable foreign keys preserve generated nulls. One-to-one capacity counts
  only non-null child references. Required identifiers cannot be empty or null.
- String-pattern lengths describe the entire string, including any synthetic
  prefix. Short non-sensitive strings use random characters where a prefix does
  not fit. A required string cannot have a zero maximum length.

Regenerate affected fixtures and review resulting differences. A fixed seed
remains reproducible within the recorded generator version and environment;
it does not promise identical bytes across this upgrade.

## Current Checkout: Validation Consistency

Validation interprets CSV scalar values using the declared field types without
mutating caller rows. Integer comparisons and integer sum/count calculations
preserve precision, and malformed composite keys produce validation errors.
Formula and aggregate calculations follow their combined dependencies; cycles
and multiple calculations writing the same target fail before publication.
Temporal and conditional repairs participate in that dependency graph. Static
cycles are rejected even when an old sequence happened to converge (for example,
opposing temporal repairs requiring both `a <= b` and `b <= a`). Replace such
cycles with an acyclic specification; there is no fixed-point search.
Previously accepted invalid datasets may now fail, and corrected calculation
ordering may change generated values under the same seed. Revalidate affected
artifacts and review regenerated fixtures.

## Publication And Validation

Valid, edge, and load-test generation must pass all core schema, relationship,
constraint, and privacy checks before returning rows or publishing output.
Turning off report sections does not disable these generation checks. Business
rule mutations are checked again before publication. Failures preserve existing
output and do not publish a new successful bundle.

Explicit mixed and negative generation still publish controlled-invalid data
with validation evidence for formats that can represent those rows. Parquet
rejects the entire export when an intentionally invalid value is incompatible
with its declared physical type; no partial dataset or manifest is published,
and an existing output remains unchanged. Row privacy remains mandatory in
every mode.
Standalone `validate` now inspects row values when its privacy section is
enabled, in addition to checking specification safety. CSV numeric values are
interpreted using their declared numeric type before privacy classification.
This decoding exception applies to revalidation only; generated formula and
business-rule strings retain the strict pre-export privacy check.

These checks detect recognizable sensitive strings using the existing synthetic
namespace policy. They do not certify anonymity or prove that data has never
come from a source. Keep the source-row checks and organization-specific review.

The solver does not search for a solution to arbitrary interacting rules.
Formula/aggregate dependency ordering does not resolve every interaction with
temporal or conditional rules. If those changes invalidate another rule, the
operation fails; revise the specification rather than consuming partial output.
Numeric sampling remains uniform between configured bounds and foreign key
assignment remains round-robin among non-null child rows. These are not
claims of preserving correlations or source fan-out distributions.
