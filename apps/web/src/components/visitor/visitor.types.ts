// What a business's chat page shows its visitors when the API doesn't give it
// the chat (design 2e): an address no business has, a chat that isn't
// available, or a page that couldn't load.
export type VisitorPageState = "notFound" | "unavailable" | "loadError";
