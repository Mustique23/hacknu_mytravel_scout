export interface Organization {
  _id: string;
  organization_id: string;
  name: string;
  city: string | null;
  region: string | null;
  address: string | null;
  coordinates: { lat: number; lon: number } | null;
  accommodation_type: string | null;
  contacts: {
    phones?: string[];
    email?: string;
    website?: string;
  };
  website: string | null;
  social_media: Record<string, string>;
  description: string | null;
  seo_description: string | null;
  whatsapp_template: string | null;
  capacity: Record<string, number> | null;
  price_range: Record<string, number> | null;
  photos: string[];
  reviews: {
    rating: number;
    count: number;
    items: Review[];
  } | null;
  infrastructure: string[];
  amenities: string[];
  verification_status: string;
  sources: string[];
  created_at: string;
  updated_at: string;
}

export interface Review {
  id: string;
  rating: number;
  text: string;
  date_created: string;
  user: {
    name: string;
    photo_preview_urls?: {
      url: string;
    };
  };
}

export interface OrganizationsResponse {
  total: number;
  skip: number;
  limit: number;
  data: Organization[];
}

export interface StatsResponse {
  raw_data_count: number;
  organizations_count: number;
  sources: { source: string; count: number }[];
}

export type LeadTemperature = 'hot' | 'warm' | 'cold';
