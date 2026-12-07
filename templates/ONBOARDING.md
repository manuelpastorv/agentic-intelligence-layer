# One prompt to build your project's intelligence layer

Open this clone in your preferred coding agent with local shell and files. Copy this prompt. The goal is a useful first decision workflow, not a comprehensive taxonomy.

> Read AGENTS.md, docs/ADVISOR.md and ADVISOR_CONTRACT.md. Help me turn my project into an AI-native intelligence layer. Ask the seven onboarding questions below, adapting them to my situation; don't invent details I haven't given you. Start with one high-value recurring decision, define what success looks like and what evidence is needed, and configure an editable profile and organization policy in a private workspace. If I already have an organizational workspace, attach rather than overwrite. Ask me to review the proposed profile, policy and exclusions before activation; I will explicitly confirm. Ingest only authorized sources and preserve provenance, gaps and contradictions. Prepare the first decision contract and evidence packet. Analyze options with its configured criteria, challenge my assumptions, disclose uncertainty, submit a source-bound draft and explain the trade-offs. Do not grant yourself authority. If evidence changes, prepare a fresh task. Help me evaluate the result and preserve only reviewed decisions and general method lessons. Keep real data out of the public repository.

## Seven questions

1. **North Star:** What project or organization is this? What outcome are we trying to achieve?
2. **Decisions:** What recurring decision would be valuable to improve? Who owns that decision?
3. **Success:** How would we judge a good result? What criteria and constraints are not negotiable?
4. **Context:** Who is affected, what risks matter, and what must the agent never do?
5. **Evidence:** Which authorized sources, areas and specific metrics answer each part of the question? Where are we missing evidence?
6. **Intellectual work:** Do we need diagnosis, options, research, risk review or a customized playbook? What should the output look like?
7. **Review and learning:** Who checks accuracy and usefulness? What triggers escalation? Which results can be recorded as reviewed decisions or methodological lessons?

## What the agent configures

- `organization.json` and private `inbox`: source areas, principals, document restrictions, aliases, and ingestion; `metadata.json`: dates, types and entities.
- `advisor/profile.json`: project context, North Star, success measures, stakeholders, constraints, excluded actions, permitted principals, role, language, behaviors, escalation, reviewers, evaluation rubric.
- **Decision Map** (in profile): decision ID, owner, question, criteria and evidence lanes, analytical playbook, deliverable. Start with 1–3 decisions, not dozens.
- **Evidence lanes:** one focused retrieval query per lane, areas, optional exact entity and curated metric scope, required vs optional.
- **Analytical playbooks:** steps and minimum findings, hypotheses, options and risks; edit or add purpose-built playbooks. They guide the agent, not deterministic reasoning.
- **Output contract:** frozen profile/snapshot, then draft with traceable findings, competing hypotheses, options/criteria, risks, recommendation, gaps, actions.
- **Human evaluation:** check precision, coverage, analysis, actionability and uncertainty against sources and actual decision requirements; retain critical failures and improvement lessons.

Review before activation. Do not automate approvals. The onboarding target is a focused first work session; no measured claim is made about human setup time. Examples are downloadable worked illustrations, not ready-made advice on your project.
