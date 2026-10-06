# Hunter Metrics

Monster Hunter Steam Analytics & Hunter Tools.

Hunter Metrics is an unofficial community project for exploring Monster Hunter player activity on Steam and, eventually, providing useful tools for hunters.

## Project Goals

The project is being built around two main areas:

### Steam Analytics

* Current Steam player counts
* Historical player activity
* Concurrent player trends
* All-time peak comparisons
* Game-to-game comparisons
* Player activity rankings

### Hunter Tools

Planned features include:

* Weapon information
* Combos and move references
* Monster information
* Weakness lookups
* Armor and skill information
* Build planning
* Crafting and material tools
* Damage and other gameplay calculators

## Architecture

Hunter Metrics uses separate frontend and backend repositories.

### Backend

* Python
* Flask
* REST API
* Steam Web API
* Supabase for historical telemetry

### Frontend

The frontend will be developed separately using lightweight HTML, CSS, and JavaScript.

The frontend will communicate with the backend API and will not access Steam or Supabase directly.

## Repository

This repository contains the Hunter Metrics backend.

The frontend will live in a separate repository:

`hunter-metrics-frontend`

## Status

The project is currently under active development.

The initial focus is establishing the backend architecture and Steam player telemetry pipeline before expanding into Hunter Tools.

## Disclaimer

Hunter Metrics is an unofficial community project and is not affiliated with or endorsed by Capcom or Monster Hunter.

Monster Hunter is a trademark of Capcom Co., Ltd.
