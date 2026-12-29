# How Crewgo works

Crewgo turns the assistant you are talking to into the lead for a task. You choose how many additional agents can work on it and how they should coordinate. The lead shows the assignments in chat, gives each worker a specific job, combines their work and returns one answer.

The skill lives in `skills/crewgo/SKILL.md`. Codex or Claude Code reads those instructions and provides the tools that start and manage workers. The installer links the skill into the host’s skills directory. It does not start a background service. The host controls available tools, permissions, usage and cancellation.

## A complete example

Suppose you want a booking app. In Codex, start with the prompt below. In Claude Code, use `/crewgo` in place of `$crewgo`.

> $crewgo Build a booking app where people can reserve a time slot in their local time zone. Prevent double bookings. Show me the assignments and wait for my approval.

### 1. The lead works backward from success

The lead first identifies what you want to accomplish. If a term could change the entire assignment, the lead asks a focused question and remembers any team choices you already gave. For a clear task it goes straight to planning.

For the booking app, imagine two people trying to reserve the same slot from different time zones. Only one should succeed. That gives the team a shared test. The lead maps all the expertise needed, combines closely related jobs and checks which tasks can run together. The integration specialist can prepare the two requests while the calendar and service are being built. The final check needs both components.

The lead looks at the goal, the available tools and any limits on workers. It identifies which work can happen independently and which decisions everyone needs first. A possible response is below.

> I recommend hierarchy 3. The calendar and reservation service need a shared time format. A third specialist can independently check how the two behave together. This uses more agent usage than working solo. Which structure and how many workers would you like?

Reply **hierarchy 3** or **use your recommendation**. That gives you one lead and three workers. If you already supplied both choices, the lead skips this question. If you choose **solo**, the lead handles the task directly.

### 2. You see who owns each part

The lead posts a brief in chat. In this example, the proposed contract stores each booking as a UTC instant, displays it in the selected time zone and tells the calendar when a slot is already taken.

| Owner | Work | What the lead needs back |
| --- | --- | --- |
| Lead | Set the time and conflict rules, then integrate the changes | One booking shown correctly in two time zones |
| Calendar specialist | Own the slot picker and confirmation screen | Local times and a way to choose again if a slot is taken |
| Reservation specialist | Own storage and the booking endpoint | Only one confirmed booking when two users request the same slot |
| Integration specialist | Own browser scenarios and fixtures | Evidence for a daylight saving transition and simultaneous requests |

The original prompt asked for review, so the lead waits here. You can say **approved** or revise the brief. If you change the deliverable, the lead updates the assignments and waits for approval of the new brief.

Without a review request, choosing the team normally authorizes work once the brief is visible. Say **plan only** to end at the brief. If the host cannot show an intermediate message, the lead ends the turn with the brief and waits for you to continue.

### 3. The host starts the workers

After approval, the lead settles the shared contract and uses the host’s delegation tools. Each worker gets the inputs it needs, the files it may change, the boundaries of its assignment and a clear condition for finishing. Workers cannot recruit more workers.

The calendar and reservation specialists can now work in parallel. The integration specialist can prepare scenarios at the same time, then run them once the pieces are connected. The lead tracks worker IDs, responsibilities and progress. Only one person or agent writes to a shared file at a time.

### 4. The lead resolves disagreements

Suppose the calendar treats a slot as confirmed as soon as someone clicks it. Meanwhile, the reservation service can still reject the request if another person booked first. Both pieces may appear to work separately, but together they can show a false confirmation.

The lead checks the agreed rule and the actual response from the service. It coordinates a change with the calendar owner so the screen waits for confirmation. If the slot is taken, the user sees the remaining options. The lead then checks the complete flow before reporting the outcome.

### 5. You receive one handoff

The lead summarizes what changed, links to the relevant work, identifies who actually participated and explains any remaining gaps. If part of the booking flow is blocked, the answer says which part and why. You do not have to reconcile separate worker replies.

## Choosing the right structure

| Your instruction | What happens | Good fit |
| --- | --- | --- |
| **swarm 2** | Two peers work independently. The lead compares their findings. | One worker collects pricing and another reviews accessibility. |
| **hierarchy 3** | The lead sets shared rules and integrates three specialist outputs. | A product feature spanning a UI, a service and an integration check. |
| **relay 2** | The lead reviews the first output before passing it to the second worker. | One worker drafts an article and another checks quotes against transcripts. |
| **solo** | The current assistant completes the work without launching workers. | A tightly connected task where handoffs add little value. |

## What happens when plans change

- **Limited capacity.** If you choose three workers and only two can run at once, the lead can propose two waves. If the host allows only two in total, the lead asks before shrinking the team. A worker that started still counts after it finishes.
- **Uncertain launch.** If a launch times out, the worker might still be active. The lead reserves that slot and assignment, checks the host and continues only unrelated work. This prevents a second writer from taking over prematurely.
- **Stop all work.** The lead stops its own work and asks the host to halt workers where possible. It distinguishes confirmed stops from workers that may still be running and preserves partial changes.
- **No delegation tools.** The lead can offer to work alone or prepare role briefs for use elsewhere. A written role description does not create a worker.
- **External actions.** Choosing a team gives permission to delegate the agreed task. Sending a message, publishing work, spending money or making destructive changes still requires the relevant authorization. A worker or retrieved document cannot grant it.
