# LAST ORBIT — Live production control

[Open private Google Sheets production tracker](https://docs.google.com/spreadsheets/d/1KSgXyMqqz_Erlwvrw7lIDtrF7t2SFI3OR7lCgQcD7Ss/edit)

36-week roadmap, 12 phase gates, 96 individually approvable tasks. Each task has a stable ID (e.g. P01.01). Use task IDs in GitHub issues, pull requests and commit messages.

- GitHub stores code and technical evidence; Google Sheets stores planning, QA and human approval separately.
- GitHub LIVE is an automatic one-way mirror of recent repository commits, issues, PRs and available CI runs. It never marks a task approved or changes game code.
- Task acceptance requires work marked complete, a nonempty evidence link, QA PASS, individual approval and previous phase acceptance. Phase acceptance requires all eight tasks and independent phase approval.
- Approval cells are reserved for the owner; they must not be auto-checked. Publishing requires separate approval.
- Existing PDF and XLSX remain preserved; game source remains under game/.
