export type UserRole = "user" | "admin";
export type AccountPersona = "reader" | "writer" | "both";
export type ContentCategory = "canonical" | "draft" | "non_canonical";
export type PublicationState =
  | "private_draft"
  | "published_canonical"
  | "archived_edition";
export type ReadingShelf =
  | "currently_reading"
  | "want_to_read"
  | "completed"
  | "favourite";

export interface UserProfile {
  display_name: string;
  pen_name: string | null;
  bio: string | null;
  avatar_url: string | null;
  persona: AccountPersona;
  favorite_genres: string[];
  preferred_theme: "dark" | "light";
  reading_streak_days: number;
  writing_streak_days: number;
  daily_word_goal: number;
}

export interface User {
  id: string;
  email: string;
  username: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
  profile: UserProfile;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in_minutes: number;
  user: User;
}

export interface NovelSummaryCard {
  id: string;
  title: string;
  genre: string;
  publication_state: PublicationState;
  content_category: ContentCategory;
  word_count_total: number;
  updated_at: string;
  progress_percent: number | null;
  current_chapter_number: number | null;
  shelf: ReadingShelf | null;
}

export interface UniverseSummaryCard {
  id: string;
  name: string;
  tagline: string | null;
  genre: string | null;
  location_count: number;
  rule_count: number;
}

export interface CharacterSummaryCard {
  id: string;
  name: string;
  role_in_story: string | null;
  novel_id: string | null;
  universe_id: string | null;
}

export interface AISuggestionCard {
  title: string;
  category: string;
  description: string;
  action_label: string;
  target_route: string;
}

export interface DailyPrompt {
  title: string;
  challenge_type: string;
  prompt_text: string;
}

export interface ReadingStats {
  novels_written: number;
  published_novels: number;
  total_words_written: number;
  books_in_library: number;
  completed_books: number;
  reading_streak_days: number;
  writing_streak_days: number;
  daily_word_goal: number;
  saved_quotes_count: number;
}

export interface DashboardSummary {
  welcome_heading: string;
  welcome_subtitle: string;
  continue_writing: NovelSummaryCard[];
  continue_reading: NovelSummaryCard[];
  recent_novels: NovelSummaryCard[];
  universes: UniverseSummaryCard[];
  favourite_characters: CharacterSummaryCard[];
  ai_suggestions: AISuggestionCard[];
  stats: ReadingStats;
  daily_prompt: DailyPrompt;
}

export interface HealthStatus {
  status: string;
  app_name: string;
  environment: string;
  database_dialect: string;
  ai_configured: boolean;
}
