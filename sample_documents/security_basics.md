# Secure Development Notes

Secure software development integrates security checks throughout design, coding, testing and deployment.

## Authentication and authorization

Authentication establishes who a user is. Authorization decides what that authenticated identity may access. Applications should validate authorization on the server for every sensitive operation.

## Input handling

Validate input at trust boundaries. Use parameterized database queries instead of constructing SQL with untrusted strings. Encode output for the destination context to reduce injection risks.

## Logging

Security logs should record event type, time, severity and safe metadata. They should avoid passwords, access tokens, complete prompts and sensitive document contents.

## Incident response

A useful incident response process includes preparation, detection, containment, eradication, recovery and lessons learned. Keep evidence handling and chain-of-custody requirements in mind.
