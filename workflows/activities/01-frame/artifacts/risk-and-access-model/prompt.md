# Risk and Access Model Prompt

Define the access a service needs in client environments and the risks that
come with it, so a client's security reviewer can approve or refuse it.

## Purpose

Answers: **What can the provider touch, who approves it, and what could go
wrong?**

Threat Model and Security Architecture own the security of a system the team
builds. Business Case owns investment risk. This artifact owns the risk of
working inside someone else's environment. It governs the Delivery Model: a
delivery design may not assume access that this model does not grant.

## Reference Anchors

- `docs/resources/nist-privacy-framework.md` grounds data handling.

## Key Principles

- **Derive access from scope.** Start from service items and ask what each
  needs. Access with no item behind it is removed.
- **Prefer named, time-limited, client-controlled access.** Explain every
  shared account, standing administrator role, and credential the client cannot
  revoke alone.
- **Classify actions by consequence.** Reading is not changing. Changing is not
  deleting. Automation and AI agents get a row of their own and the same gates.
- **Plan the end.** State how access, data copies, and credentials are removed
  when a person leaves or the contract ends.
- **Write for the skeptic.** The reader is a security lead deciding whether to
  say no.
- **Keep it generic.** This describes the service. Client-specific access
  records live in the client's own system.

## Quality Checklist

- [ ] Every access row cites a service item and rejects a lower level
- [ ] Grant, review, emergency, departure, and exit each have an owner and limit
- [ ] Every destructive, service-stopping, or cost-raising action has an approver
- [ ] Data the provider sees, copies, and keeps is stated, including none
- [ ] Each risk has one owner
- [ ] No secret, host, account identifier, or client name appears
