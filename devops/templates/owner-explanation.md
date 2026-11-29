# What Broke in Your Pipeline / Deployment

## The short answer
<2–3 plain-language sentences explaining which stage failed and why, without jargon.>

## Evidence from your logs / plan
<The exact first failing step, error line, or risky plan replacement that explains the problem.>

## What you can safely do right now
- <Safe PR fix or check within the repo owner's access—never force-pushing `main` or disabling tests.>

## What to avoid
- <1–2 risky traps (e.g., don't keep clicking re-run on an upstream failure, don't commit secrets into YAML, don't apply a plan that replaces a database).>

## Next step
- <Verification step or handoff to the Platform/DevOps Request below.>
