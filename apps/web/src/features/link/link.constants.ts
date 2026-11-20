// A link's address, as the API's businesses.public_slug: lowercase words
// joined by single hyphens, 3 to 40 characters.
export const PUBLIC_SLUG_PATTERN = /^[a-z0-9]+(-[a-z0-9]+)*$/;
export const PUBLIC_SLUG_MIN_LENGTH = 3;
export const PUBLIC_SLUG_MAX_LENGTH = 40;
