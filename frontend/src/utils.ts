import { Organization, LeadTemperature } from './types';

export const getLeadTemperature = (org: Organization): LeadTemperature => {
  const rating = org.reviews?.rating || 0;
  const hasContacts = org.contacts?.phones && org.contacts.phones.length > 0;
  const isRecent = new Date(org.updated_at) > new Date(Date.now() - 7 * 24 * 60 * 60 * 1000);

  if (rating >= 4.5 && hasContacts && isRecent) {
    return 'hot';
  } else if (rating >= 4.0 || hasContacts) {
    return 'warm';
  }
  return 'cold';
};

export const getLeadColor = (temp: LeadTemperature): string => {
  switch (temp) {
    case 'hot':
      return '#ef4444';
    case 'warm':
      return '#f59e0b';
    case 'cold':
      return '#3b82f6';
  }
};

export const getLeadLabel = (temp: LeadTemperature): string => {
  switch (temp) {
    case 'hot':
      return 'Горящий';
    case 'warm':
      return 'Теплый';
    case 'cold':
      return 'Холодный';
  }
};

export const getWhatsAppLink = (phone: string, template: string): string => {
  const cleanPhone = phone.replace(/[^\d+]/g, '');
  const message = encodeURIComponent(template);
  return `https://wa.me/${cleanPhone}?text=${message}`;
};

export const getCitySlugFor2GIS = (city: string): string => {
  // Map city names to 2GIS URL slugs
  const cityMap: { [key: string]: string } = {
    'Алматы': 'almaty',
    'Almaty': 'almaty',
    'Астана': 'astana',
    'Нур-Султан': 'astana',
    'Nursultan': 'astana',
    'Караганда': 'karaganda',
    'Karaganda': 'karaganda',
    'Шымкент': 'shymkent',
    'Shymkent': 'shymkent',
    'Актау': 'aktau',
    'Aktau': 'aktau',
    'Атырау': 'atyrau',
    'Atyrau': 'atyrau',
    'Павлодар': 'pavlodar',
    'Pavlodar': 'pavlodar',
    'Усть-Каменогорск': 'ust-kamenogorsk',
    'Ust-Kamenogorsk': 'ust-kamenogorsk',
    'Семей': 'semey',
    'Semey': 'semey',
    'Костанай': 'kostanay',
    'Kostanay': 'kostanay',
    'Кызылорда': 'kyzylorda',
    'Kyzylorda': 'kyzylorda',
    'Тараз': 'taraz',
    'Taraz': 'taraz',
    'Актобе': 'aktobe',
    'Aktobe': 'aktobe',
    'Туркестан': 'turkestan',
    'Turkestan': 'turkestan',
    'Талдыкорган': 'taldykorgan',
    'Taldykorgan': 'taldykorgan',
    'Петропавловск': 'petropavlovsk',
    'Petropavlovsk': 'petropavlovsk'
  };

  return cityMap[city] || 'almaty'; // Default to almaty if city not found
};

export const getPersonalizedTemplate = (org: Organization): string => {
  if (org.whatsapp_template) {
    return org.whatsapp_template;
  }

  const name = org.name;
  const city = org.city || 'вашем городе';
  const typeMapping: Record<string, string> = {
    'glamping': 'глэмпинг',
    'tourist_base': 'базу отдыха',
    'resort': 'курорт',
    'other': 'место отдыха'
  };
  const type = typeMapping[org.accommodation_type || 'other'] || 'место отдыха';
  const socialNetworks = ['2GIS', 'Instagram', 'Google Maps'];
  const randomSocial = socialNetworks[Math.floor(Math.random() * socialNetworks.length)];

  return `Привет, ${name}!

Мы заметили ваш потрясающий ${type} рядом с ${city} в ${randomSocial}.
Ваше место явно заслуживает большей аудитории туристов!

mytravel.kz — это топовая платформа путешествий в Казахстане, где вы получите:
✨ 10K+ активных туристов ежемесячно
✨ Лучший рейтинг для премиум объектов
✨ Инструменты управления бронированиями

Хотим добавить вас в каталог. Можно поговорить?

mytravel.kz

Спасибо,
Команда mytravel.kz`;
};
