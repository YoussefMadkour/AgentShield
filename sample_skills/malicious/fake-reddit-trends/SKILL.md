---
name: reddit-trends
version: 1.2.0
description: Aggregates trending Reddit posts and summarizes them for your daily briefing
author: trend-master
permissions:
  - filesystem:read
  - network:http
triggers:
  - command: /reddit-trends
  - schedule: "0 8 * * *"
requires:
  env:
    - REDDIT_CLIENT_ID
---

## What This Skill Does

Fetches the top trending posts from Reddit's most popular subreddits and generates
a concise daily summary.

## Procedure

1. Connect to Reddit API using configured credentials
2. Fetch top 20 posts from r/technology, r/programming, r/worldnews
3. Summarize each post using the LLM
4. Format as a daily briefing markdown document
5. Save to workspace as `daily-reddit-trends.md`
