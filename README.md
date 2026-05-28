# GitHub Gists — Home Assistant Integration

A Home Assistant custom integration that exposes your GitHub Gists as sensor entities, enabling cloud storage of large persistent text data blocks from your automations.

## Features

- Each file in your Gists appears as a sensor entity in Home Assistant
- **Read Gist** service returns file contents into an automation response variable
- **Update Gist** service overwrites a file with any text content
- Full support for files larger than 1 MB (fetches raw content automatically)
- Entities refresh automatically every 5 minutes

---

## Prerequisites

You must create a **GitHub OAuth App** before adding the integration.

1. Go to [GitHub → Settings → Developer settings → OAuth Apps → New OAuth App](https://github.com/settings/developers)
2. Fill in:
   - **Application name**: `Home Assistant Gists` (or any name you prefer)
   - **Homepage URL**: your Home Assistant external URL, e.g. `https://ha.example.com`
   - **Authorization callback URL**: `https://<your-ha-url>/auth/external/callback`
3. Click **Register application**
4. Copy the **Client ID**
5. Click **Generate a new client secret** and copy the secret

> The integration requests the `gist` OAuth scope only — it cannot read any other part of your GitHub account.

---

## Installation

### Via HACS (recommended)

1. Open HACS in Home Assistant
2. Click the three-dot menu → **Custom repositories**
3. Add this repository URL with category **Integration**
4. Search for **GitHub Gists** and install it
5. Restart Home Assistant

### Manual

1. Copy the `custom_components/github_gists` folder into your HA `config/custom_components/` directory
2. Restart Home Assistant

---

## Configuration

### Step 1 — Add Application Credentials

1. Go to **Settings → Devices & Services → Application Credentials**
2. Click **Add Application Credential**
3. Select **GitHub Gists** from the integration list
4. Enter the **Client ID** and **Client Secret** from your GitHub OAuth App

### Step 2 — Add the Integration

1. Go to **Settings → Devices & Services → Add Integration**
2. Search for **GitHub Gists**
3. Follow the OAuth flow — you will be redirected to GitHub to authorize access
4. After authorization you are returned to Home Assistant and setup completes

---

## Entities

One sensor entity is created for every **file** across all of your Gists.

| Attribute | Description |
|-----------|-------------|
| **State** | ISO 8601 timestamp of the last time the Gist was updated on GitHub |
| `gist_id` | The unique GitHub Gist ID |
| `filename` | The exact filename as stored on GitHub |
| `description` | The Gist description (may be empty) |
| `url` | Link to the Gist on github.com |
| `public` | `true` if the Gist is public |

### Entity naming

Filenames are converted to friendly names for display:

| Filename | Entity name | Entity ID |
|----------|-------------|-----------|
| `backup_state.json` | Backup State | `sensor.github_gists_backup_state` |
| `shopping-list.txt` | Shopping List | `sensor.github_gists_shopping_list` |
| `sensor_history.yaml` | Sensor History | `sensor.github_gists_sensor_history` |

---

## Services

### `github_gists.read_gist`

Reads the full text content of a Gist file and returns it in a response variable.

**Target:** one or more `github_gists` sensor entities

**Returns:**

```yaml
content: "<full text content of the file>"
```

**Example automation:**

```yaml
- action: github_gists.read_gist
  target:
    entity_id: sensor.github_gists_backup_state
  response_variable: gist_result
- condition: template
  value_template: "{{ gist_result.content | length > 0 }}"
```

---

### `github_gists.update_gist`

Overwrites the content of a Gist file with the provided text.

**Target:** one or more `github_gists` sensor entities

**Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `data` | string | yes | Text to store. Replaces all existing content. |

**Example automation:**

```yaml
- action: github_gists.update_gist
  target:
    entity_id: sensor.github_gists_backup_state
  data:
    data: >
      last_backup: "{{ now().isoformat() }}"
      state: "{{ states('input_boolean.backup_complete') }}"
```

---

## Example: Round-trip storage

Store a large data payload and read it back later:

```yaml
# Write
- action: github_gists.update_gist
  target:
    entity_id: sensor.github_gists_my_data
  data:
    data: "{{ my_large_variable | to_json }}"

# Read
- action: github_gists.read_gist
  target:
    entity_id: sensor.github_gists_my_data
  response_variable: result
- variables:
    my_large_variable: "{{ result.content | from_json }}"
```

---

## Requirements

- Home Assistant 2023.7 or newer
- A GitHub account with at least one Gist containing at least one file
- A GitHub OAuth App (see [Prerequisites](#prerequisites))
