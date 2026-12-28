# Seed Ticket Data Contract (`tickets.json`)

| Field | Type | Description | Indexing Role |
| :--- | :--- | :--- | :--- |
| `ticket_id` | `string` | Unique identifier (e.g., `T-1104`) | Payload / citation ID |
| `category` | `string` | One of 8 taxonomy values (`auth`, `sync`, `render`, `billing`, `export`, `perm`, `perf`, `api`) | Keyword payload filter |
| `subject` | `string` | Short issue summary | Dense + sparse text input (boosted) |
| `description` | `string` | Detailed problem report | Dense + sparse text input |
| `resolution_notes` | `string` | Verified fix applied by support | Display only (do not leak into query matching) |
| `tags` | `string[]` | Issue keywords | Keyword payload filter + sparse text |
| `created_at` | `string` | ISO date (`2025-10-03` – `2025-11-30`) | Payload metadata |
| `status` | `string` | Resolution state (e.g., `resolved`) | Keyword payload filter |