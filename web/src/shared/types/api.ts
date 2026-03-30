export type ApiLikeError = {
  message?: string;
  response?: { data?: { message?: string; error?: string } };
};
