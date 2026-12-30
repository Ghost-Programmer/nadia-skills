---
name: foursquare-places
description: Discovers and recommends places to go—restaurants, cafes, nightlife, attractions, hotels, parks, and local hidden gems—using Foursquare Places via the Composio MCP server (primary) or Foursquare Places API v3 (fallback), with ratings, hours, insider tips, and optional World Map plotting.
---

# Foursquare Places to Go Skill (`FoursquarePlacesSkill`)

## 1. Purpose

Use this skill whenever the user asks for **places to go**, dining recommendations, coffee shops, nightlife, weekend outings, travel itineraries, nearby venues, or venue details (ratings, price tier, hours, address, insider tips).

## 2. Primary Workflow — Foursquare via Composio MCP

1. **Locate Foursquare Tools**:
   - Call `callMcpServerTool(serverName: "Composio", toolName: "COMPOSIO_SEARCH_TOOLS", arguments: {"queries": [{"use_case": "foursquare search places nearby venue details tips"}]})`.
   - Common Foursquare tool slugs include place search (`FOURSQUARE_PLACE_SEARCH` / `FOURSQUARE_SEARCH_PLACES`), place details (`FOURSQUARE_GET_PLACE_DETAILS`), and venue tips/reviews (`FOURSQUARE_GET_PLACE_TIPS`).
2. **Verify Connection**:
   - If Foursquare requires authentication in Composio, invoke `COMPOSIO_MANAGE_CONNECTIONS` for toolkit `foursquare` and share the connect link with the user.
3. **Query Places**:
   - Execute place search via `COMPOSIO_MULTI_EXECUTE_TOOL` using:
     - `query` (e.g., `"Italian restaurant"`, `"quiet coffee shop"`, `"live music"`, `"family attractions"`)
     - `near` (city/neighborhood, e.g., `"Austin, TX"`) or `ll` (`"lat,lon"`)
     - Optional `radius`, `open_now: true`, `min_price`/`max_price`, `sort: "RATING"` or `"DISTANCE"`, and `limit`.
   - For the top 3–5 picks, fetch venue details and tips if available to include hours, rating, price level, and standout insider tips.

## 3. Fallback Workflow — Direct Foursquare Places API v3

If the Composio Foursquare toolkit is unavailable and a `FOURSQUARE_API_KEY` environment variable is configured, query Foursquare Places API v3 via `executeSessionCommand`:

```bash
curl -sG "https://api.foursquare.com/v3/places/search" \
  -H "Authorization: $FOURSQUARE_API_KEY" \
  -H "Accept: application/json" \
  --data-urlencode "query=<query>" \
  --data-urlencode "near=<city_or_area>" \
  --data-urlencode "limit=5"
```

## 4. Presenting Recommendations

Present curated places in a crisp, inviting Markdown list or table including:

- **Place Name** & **Category**
- **Rating / Price Tier** & **Open Now / Hours**
- **Address / Distance**
- **Why It Fits** (matching the user's preferences from `searchMemory` + Foursquare tips)

### Optional Follow-Ups
- **Plot on World Map**: If the user wants to see the recommendations visually, plot each venue with `addMapPin` (`category: "place"`, coordinates from the Foursquare result) and call `showMap()`.
- **Remember Favorites**: When the user likes a spot or mentions cuisine/atmosphere preferences, store it via `saveMemory(category: "user_preference", tags: "places, dining, foursquare")`.
- **Add to Calendar**: Offer to add a selected dinner, outing, or reservation to Google Calendar via `CalendarSkill`.
