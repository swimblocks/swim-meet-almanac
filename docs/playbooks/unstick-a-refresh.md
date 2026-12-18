# Unstick a Refresh left running

When a Refresh stays `RUNNING` after its run died.

Do nothing: the next hourly run fails any Refresh that has been `RUNNING` for more than 30
minutes, with `TIMEOUT`.
