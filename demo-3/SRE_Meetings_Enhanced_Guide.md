# SRE Meetings -- Complete Practical Guide

This guide expands on the common meetings conducted by Site Reliability
Engineering (SRE) teams. It explains **why each meeting exists, who
participates, the agenda, expected outputs, best practices, and
real-world examples.**

------------------------------------------------------------------------

# 1. Daily Stand-up

## Objective

Synchronize the SRE team and identify blockers before they become
incidents.

## Duration

15 minutes

## Participants

-   SRE Engineers
-   Platform Engineers
-   Team Lead
-   On-call Engineer

## Agenda

1.  What was completed yesterday?
2.  What will be done today?
3.  Any production issues?
4.  Any blockers?
5.  High-priority deployments?

## Outputs

-   Daily action plan
-   Escalated blockers
-   Ownership assignments

## Best Practices

-   Keep technical discussions out of the stand-up.
-   Focus on coordination.
-   Track action items.

------------------------------------------------------------------------

# 2. Production Health Check

## Objective

Review the current health of production systems before users report
issues.

## Review Areas

-   Availability
-   CPU & Memory
-   Disk Usage
-   Network
-   Error Rate
-   Request Rate
-   Latency (P50, P95, P99)
-   SLO Burn Rate
-   Capacity Trends

## Typical Dashboards

-   Grafana
-   Prometheus
-   Kubernetes
-   Cloud Monitoring

## Outputs

-   Preventive actions
-   Capacity planning tasks
-   Alert tuning

------------------------------------------------------------------------

# 3. On-Call Handover

## Objective

Transfer operational knowledge between outgoing and incoming on-call
engineers.

## Handover Checklist

-   Open incidents
-   Active alerts
-   Temporary workarounds
-   Pending deployments
-   High-risk services
-   Maintenance windows

## Deliverables

-   Updated handover document
-   Ownership transfer
-   Known risks

------------------------------------------------------------------------

# 4. Incident Bridge (War Room)

## Objective

Restore production services as quickly as possible.

## Roles

-   Incident Commander
-   Communications Lead
-   Scribe
-   Subject Matter Experts
-   Service Owners

## Activities

-   Assess impact
-   Assign investigation
-   Execute mitigation
-   Provide stakeholder updates
-   Restore service

## Success Metric

-   Reduced MTTR (Mean Time To Recovery)

------------------------------------------------------------------------

# 5. Root Cause Analysis (RCA)

## Objective

Identify the actual root cause rather than symptoms.

## Techniques

-   5 Whys
-   Fishbone Diagram
-   Timeline Analysis
-   Dependency Mapping

## Deliverables

-   Root Cause
-   Contributing Factors
-   Corrective Actions
-   Preventive Actions

------------------------------------------------------------------------

# 6. Blameless Postmortem

## Objective

Learn from failures without assigning personal blame.

## Document Includes

-   Timeline
-   Customer Impact
-   Detection
-   Response
-   Root Cause
-   Lessons Learned
-   Action Items
-   Owners
-   Due Dates

------------------------------------------------------------------------

# 7. ECAB (Emergency Change Advisory Board)

## Objective

Approve emergency production changes.

## Used For

-   Security vulnerabilities
-   Production outages
-   Critical hotfixes

## Decision Criteria

-   Business impact
-   Risk
-   Rollback plan
-   Validation

------------------------------------------------------------------------

# 8. CAB (Change Advisory Board)

## Objective

Approve planned production changes.

## Checklist

-   Risk Assessment
-   Testing Completed
-   Rollback Plan
-   Monitoring Plan
-   Change Window
-   Stakeholder Approval

------------------------------------------------------------------------

# 9. Production Readiness Review (PRR)

## Objective

Ensure a service is ready before production deployment.

## Typical Checklist

-   Architecture reviewed
-   SLO/SLI defined
-   Monitoring configured
-   Alerts configured
-   Runbooks created
-   Capacity tested
-   Security reviewed
-   Backup & DR verified
-   On-call assigned

------------------------------------------------------------------------

# 10. Reliability Review

## Objective

Measure long-term reliability and drive engineering improvements.

## Review Metrics

-   Availability
-   Error Budget
-   Incident Trends
-   MTTR
-   MTBF
-   Capacity Growth
-   Reliability Investments

## Outcomes

-   Reliability roadmap
-   Technical debt prioritization
-   Release freeze decisions (if error budget exhausted)

------------------------------------------------------------------------

# Meeting Frequency Summary

  Meeting                   Frequency
  ------------------------- --------------------------------------
  Daily Stand-up            Daily
  Production Health Check   Daily
  On-Call Handover          Shift/Weekly
  Incident Bridge           During incidents
  RCA                       After incidents
  Blameless Postmortem      Within a few days of major incidents
  ECAB                      Emergency only
  CAB                       Weekly
  PRR                       Before production releases
  Reliability Review        Weekly/Monthly

------------------------------------------------------------------------

# SRE Meeting Lifecycle

``` text
Daily Stand-up
      ↓
Production Health Check
      ↓
Incident?
      │
      ├── No → Continue Operations
      │
      └── Yes
            ↓
      Incident Bridge
            ↓
      Service Restored
            ↓
      RCA
            ↓
      Blameless Postmortem
            ↓
      Preventive Improvements
            ↓
Reliability Review
```
