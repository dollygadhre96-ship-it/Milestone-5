# How this workflow works

## The idea in one sentence

This workflow turns many individual customer comments into a small set of evidence-backed decisions and messages, while keeping a person in control of anything that gets shared.

## Follow the data

1. **Collect feedback.** The CSV is the input. Each row is one public item with its date, source, and the customer’s wording. Keeping the source and date lets us verify quotes and limit the review window.
2. **Cluster themes.** Similar comments are grouped, such as app reliability, access to funds, fee clarity, or feature requests. A cluster count is only a count in this sample; it is not automatically representative of all customers.
3. **Choose the fee issue.** We look for a specific repeated misunderstanding in the customer wording. In this sample, customers ask if MF Prime is free and compare different expense-ratio numbers. Those are related questions, but they are not the same fee.
4. **Check the facts.** Use official product material to distinguish the display and product rules: BER is the base expense figure shown; TER is total scheme expenses. MF Prime is optional and future investments after activation use regular plans. Direct plans remain available as a separate DIY option.
5. **Write for two audiences.** Product gets a short pulse: themes, quotes, what may be going wrong, and actions to investigate. Support gets a reusable factual explanation. The pulse may contain hypotheses; the fee snippet should state verified facts.
6. **Ask before sharing.** The prototype previews both outputs and pauses at an approval checkbox. Only after approval does it append a structured entry to a local mock Notes log and generate an unsent email draft.

## Who does which part?

| AI contribution | Human contribution |
|---|---|
| Group similar comments and count themes in the chosen sample. | Choose the product and review window; remove irrelevant or personal data before use. |
| Find fee-related language and suggest the recurring point of confusion. | Confirm that the issue is repeated in the source data and that the three quotes are exact. |
| Draft the weekly note and a neutral fee explanation from approved facts. | Check every fee statement against official sources and edit anything unclear or unsupported. |
| Format a Notes entry and an unsent email draft. | Give explicit approval before any internal write; decide separately whether to send the email. |

## What is AI in this prototype?

This version demonstrates the workflow and approval handoff, but its theme grouping uses transparent keyword rules rather than an LLM call. In a production version, an AI model would return themes, review IDs and short evidence excerpts in a structured format. The human would verify those against the CSV, correct the result, and only then approve the MCP write. Keep the source rows and model result together so each summary claim can be traced back to feedback.

## Why use two outputs?

Product needs a signal that helps prioritize investigation. Support needs precise language that can answer a customer’s question consistently. A weekly note should not be copied verbatim into a customer reply because it may include hypotheses or internal actions.

## What “BER vs TER” means here

- **BER (Base Expense Ratio):** the base scheme-expense figure Groww says it now shows on fund pages.
- **TER (Total Expense Ratio):** the wider expense measure: BER plus applicable brokerage, transaction costs, and statutory levies. Groww says these costs are reflected in the fund NAV rather than deducted separately from a bank account.
- **Direct vs regular plan:** two plan types for a scheme. Regular plans include distributor commission in scheme expenses and typically have higher expense ratios than direct plans. MF Prime is optional and routes future investments through regular plans when activated.

So a lower BER display beside a higher TER reported elsewhere is not, on its own, proof of a hidden Groww platform fee. A customer should check the exact plan and the current scheme factsheet or offer documents. This explanation is educational, not investment advice.

## What is simulated

The local prototype uses transparent keyword rules instead of a hosted AI classifier. Its “MCP” step is a simulated local Notes append and `.eml` draft because no external Docs/Notion or Gmail account is connected. It never sends an email or writes to an external workspace.
