// Where a meter first warns, as the API does for the period's questions
// (limits/constants.py): 80 %, rounded up.
export const NEAR_LIMIT_PERCENT = 80;

// The breakdowns' rows (design 2i): the API's field and its message key.
export const BREAKDOWNS = {
  channels: [
    { field: "link", key: "link" },
    { field: "widget", key: "widget" },
  ],
  languages: [
    { field: "es", key: "es" },
    { field: "en", key: "en" },
  ],
  results: [
    { field: "answered", key: "answered" },
    { field: "not_documented", key: "notDocumented" },
    { field: "off_topic", key: "offTopic" },
  ],
} as const;
