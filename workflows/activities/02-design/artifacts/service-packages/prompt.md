# Service Packages Prompt

Group service items into packages a buyer can choose between, and set service
levels the team can keep.

## Purpose

Answers: **What can a client buy, and what are we bound to?**

The Scope Catalog owns the items. The Delivery Model owns coverage. This
artifact combines them into commitments. Pricing Model owns every price, so
this document can be shared with buyers.

## Reference Anchors

- `docs/resources/google-sre-incident-management-guide.md` grounds severity and
  response definitions.

## Key Principles

- **Offer few packages.** Two or three is usual. Each suits a different buyer
  from the Buyer Persona, and each has a reason to exist.
- **Promise only what is staffed.** Check each level against coverage hours,
  backups, and the capacity limit. A round-the-clock level needs a
  round-the-clock rotation.
- **Separate response from resolution.** Response is in the provider's control.
  Resolution often depends on the client or a vendor.
- **Define the clock.** State when it starts, what pauses it, and which system
  records it.
- **Define severity by effect on the client**, not by the provider's effort.
- **State the remedy and its limit.** Legal terms belong in the contract; name
  the intent here and mark it for legal review.

## Quality Checklist

- [ ] Every included item cites an `SVC` ID
- [ ] Every level has a clock, a start, a stop, and a data source
- [ ] Every level fits the Delivery Model's coverage and capacity
- [ ] Severity is defined by client effect with an example
- [ ] No price appears
