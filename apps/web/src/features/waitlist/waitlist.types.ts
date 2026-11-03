export type WaitlistField = "name" | "email" | "consent";

export type WaitlistFieldError =
  | "nameRequired"
  | "nameTooLong"
  | "emailInvalid"
  | "consentRequired";

export type WaitlistFormError = "rateLimited" | "unavailable";

export type WaitlistFormState =
  | { status: "idle" }
  | { status: "success" }
  | {
      status: "error";
      fieldErrors: Partial<Record<WaitlistField, WaitlistFieldError>>;
      formError?: WaitlistFormError;
      // What the person typed, so the form doesn't empty itself on error.
      values: { name: string; email: string; businessType: string; consent: boolean };
    };
