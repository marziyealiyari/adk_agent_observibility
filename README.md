# Agent Analytics & Observability Offer

This repository contains runtime and supporting code for the Agent Analytics & Observability offer.

The repo is intended for agent implementations, demo environment helpers, and automation scripts that support the offer across milestones.

## Repository Structure

- `agents/`: ADK agent implementations and related runtime code.
- `infra/`: Infrastructure helpers for demo environments.
- `scripts/`: Utility scripts for setup, validation, and repeatable operations.

## Related Repositories

Dataform and Looker assets are intentionally kept in separate repositories when they are connected to their native Git workflows.

Expected repository split:

- `agent-analytics-observability-offer`: agent runtime, infrastructure helpers, and scripts.
- `agent-analytics-observability-dataform`: Dataform project for transforming raw agent telemetry into curated analytics tables.
- `agent-analytics-observability-looker`: LookML project for agent observability dashboards and explores.

## Usage

Use this repository for code that runs, supports, or automates the agent demo environment.

Project overview, decisions, milestone descriptions, and general documentation are maintained in the connected Confluence space.
