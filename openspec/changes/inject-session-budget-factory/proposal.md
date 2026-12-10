# Inject configured-session budget factories

Move request-budget selection to composition through an explicit typed factory. Preserve both deadlines, session lifetime caps, parser failure rechecks, cleanup errors, frozen captures and all authority limits. No new tool or activation.
