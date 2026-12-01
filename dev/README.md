
# GenericFinder Development

## Daily startup

Run before starting a new development day:

```powershell
.\dev\start-day.ps1
```

## Automated checks

- Docker Compose startup
- Database migrations
- Ruff lint checks
- Full test suite using Poe
- Git working-tree status

## Workflow

1. Pull latest changes.
2. Run daily prechecks.
3. Review failures before starting new work.
4. Start the day's development task.
5. Implement and test changes.
6. Commit and push.
