// The same limit as the API's TestQuestionRequest.
export const QUESTION_MAX_LENGTH = 1000;

// An answer takes a search and a model call, with one retry if the model's
// reply is invalid (and twice that side by side): far longer than the API
// client's usual 10 seconds.
export const ANSWER_TIMEOUT_MS = 60_000;
