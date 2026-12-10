"""Versioned schema notes.

Database.initialize applies idempotent CREATE TABLE statements. New migrations should
be additive, preserve existing user data and never remove a user's login records.
"""
SCHEMA_VERSION=2
