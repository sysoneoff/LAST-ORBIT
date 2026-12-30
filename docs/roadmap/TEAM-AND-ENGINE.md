# LAST ORBIT — Team and engine decision

2026-12-30: Project owner directs all game-related work to sysoneoff@gmail.com (GitHub and Google Drive). Existing Google Sheets tracker is owned by SysOne. Do not create new project files in personal accounts.

## Two-person team
- Project owner: creative decisions, feature approvals, physical device testing, release authorization.
- JARVIS: implementation, original art/asset pipeline, UI, technical documentation, automated QA and build preparation, subject to available tools and access.

## Engine and target
- Godot 4, stable version to pin at implementation; Compatibility renderer first for integrated Intel UHD 630 / Iris Xe graphics; Windows and Linux initial test targets.
- Establish measured frame-time, memory and FPS baseline before content expansion. Initial target 30 FPS at a low preset, not an achieved benchmark.
- Headless server and CI test logic without needing dedicated graphics. Visual performance must be tested on actual hardware.

## QA
- Two-person local testing + automated 10-client load and reconnect tests. Automated clients do not prove real human playtest quality. Full 10-person PvP validation remains a separate pre-release gate; do not falsely mark it passed.
- Build ID/SHA, evidence, test result, individual human approval and phase gates remain separate. No public release without owner approval.

[Live tracker](https://docs.google.com/spreadsheets/d/1KSgXyMqqz_Erlwvrw7lIDtrF7t2SFI3OR7lCgQcD7Ss/edit).
