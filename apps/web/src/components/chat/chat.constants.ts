// With this many questions left or fewer, the counter warns with an amber dot (design 2c).
export const LOW_QUESTIONS_LEFT = 3;

// The same limit as the API's question requests.
export const QUESTION_MAX_LENGTH = 1000;

// An answer takes a search and a model call, with one retry if the model's
// reply is invalid (and twice that side by side): far longer than the API
// client's usual 10 seconds. The API stops at 50 and gives the question back,
// so a question the web gives up on never counts.
export const ANSWER_TIMEOUT_MS = 60_000;

// Tailwind's lg breakpoint (globals.css): from here up the sources sit beside
// the chat; below it they open in a sheet.
export const DESKTOP_MEDIA_QUERY = "(min-width: 1024px)";
