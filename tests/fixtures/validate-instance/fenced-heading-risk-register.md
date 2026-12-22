---
ddx:
  id: RISK-REG
  type: risk-register
  authoring:
    home: repo
---
# Risk Register

## Active Risks

### Vendor outage

```markdown
### RISK-001: Vendor outage
```
**Status**: Open
**Owner**: Platform lead

**Description**: The hosted queue is unavailable during a release.

**Assessment**:
- **Probability**: 2 - seen twice last year
- **Impact**: 4 - releases stall
- **Risk Score**: 8

**Mitigation**:
- **Preventive**: Keep a second queue provider warm
