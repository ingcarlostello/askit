// Whether the detail that shows next takes the focus: only after the owner
// picks a row of its list, never on the page's first load. A one-shot flag the
// row link sets and the detail's title takes (no global state, rules 11).
let isDetailFocusRequested = false;

export function requestDetailFocus(): void {
  isDetailFocusRequested = true;
}

export function takeDetailFocusRequest(): boolean {
  const isRequested = isDetailFocusRequested;
  isDetailFocusRequested = false;
  return isRequested;
}
