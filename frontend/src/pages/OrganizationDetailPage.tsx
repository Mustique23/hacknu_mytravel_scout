import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { api } from '../api';
import { Organization } from '../types';
import { getLeadTemperature, getLeadColor, getLeadLabel, getWhatsAppLink, getPersonalizedTemplate } from '../utils';

const OrganizationDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [organization, setOrganization] = useState<Organization | null>(null);
  const [loading, setLoading] = useState(true);
  const [showTemplate, setShowTemplate] = useState(false);

  useEffect(() => {
    if (id) {
      loadOrganization(id);
    }
  }, [id]);

  const loadOrganization = async (orgId: string) => {
    try {
      const data = await api.getOrganization(orgId);
      setOrganization(data);
    } catch (error) {
      console.error('Error loading organization:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Загрузка...</div>;
  }

  if (!organization) {
    return <div className="error">Организация не найдена</div>;
  }

  const temp = getLeadTemperature(organization);
  const phone = organization.contacts?.phones?.[0];
  const reviews = organization.reviews?.items?.slice(0, 5) || [];

  return (
    <div className="page detail-page">
      <button onClick={() => navigate('/')} className="back-btn">
        ← Назад к списку
      </button>

      <div className="detail-header">
        <div>
          <h1>{organization.name}</h1>
          <p className="detail-location">{organization.city}, {organization.address}</p>
        </div>
        <span
          className="lead-badge large"
          style={{ backgroundColor: getLeadColor(temp) }}
        >
          {getLeadLabel(temp)}
        </span>
      </div>

      {organization.photos && organization.photos.length > 0 && (
        <div className="photo-gallery">
          {organization.photos.slice(0, 5).map((photo, index) => (
            <img
              key={index}
              src={photo}
              alt={`${organization.name} ${index + 1}`}
              onError={(e) => {
                e.currentTarget.style.display = 'none';
              }}
            />
          ))}
        </div>
      )}

      <div className="detail-content">
        {organization.seo_description && (
          <div className="detail-section">
            <h2>О жилье</h2>
            <p style={{ lineHeight: '1.8', textAlign: 'justify' }}>{organization.seo_description}</p>
          </div>
        )}

        {organization.amenities && organization.amenities.length > 0 && (
          <div className="detail-section">
            <h2>Удобства и услуги</h2>
            <div className="amenities-grid">
              {organization.amenities.map((amenity, index) => (
                <div key={index} className="amenity-item">
                  ✓ {amenity}
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="detail-section">
          <h2>Дополнительная информация</h2>
          {organization.description && <p>{organization.description}</p>}
          {organization.accommodation_type && (
            <p><strong>Категория:</strong> {organization.accommodation_type}</p>
          )}
          {organization.sources && (
            <p><strong>Источники:</strong> {organization.sources.join(', ')}</p>
          )}
        </div>

        {organization.reviews && (
          <div className="detail-section">
            <h2>Рейтинг</h2>
            <div className="rating-display">
              <span className="rating-large">{organization.reviews.rating?.toFixed(1)}</span>
              <span className="rating-stars-large">★★★★★</span>
              <span className="rating-count">На основе {organization.reviews.count} отзывов</span>
            </div>
          </div>
        )}

        <div className="detail-section">
          <h2>Шаблон обращения</h2>
          <button
            onClick={() => setShowTemplate(!showTemplate)}
            className="toggle-btn"
          >
            {showTemplate ? 'Скрыть' : 'Показать'} шаблон
          </button>
          {showTemplate && (
            <div className="template-box">
              <pre>{getPersonalizedTemplate(organization)}</pre>
              <button
                onClick={() => navigator.clipboard.writeText(getPersonalizedTemplate(organization))}
                className="copy-btn"
              >
                Копировать
              </button>
            </div>
          )}
        </div>

        {reviews.length > 0 && (
          <div className="detail-section">
            <h2>Отзывы ({reviews.length})</h2>
            <div className="reviews-list">
              {reviews.map((review) => (
                <div key={review.id} className="review-card">
                  <div className="review-header">
                    {review.user.photo_preview_urls?.url && (
                      <img
                        src={review.user.photo_preview_urls.url}
                        alt={review.user.name}
                        className="review-avatar"
                      />
                    )}
                    <div>
                      <strong>{review.user.name}</strong>
                      <div className="review-rating">
                        {'★'.repeat(review.rating)}
                        {'☆'.repeat(5 - review.rating)}
                      </div>
                    </div>
                    <span className="review-date">
                      {new Date(review.date_created).toLocaleDateString('ru-RU')}
                    </span>
                  </div>
                  <p className="review-text">{review.text}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {organization.coordinates && organization.coordinates.lat && organization.coordinates.lon && (
          <div className="detail-section">
            <h2>Местоположение</h2>
            <div className="map-container">
              <iframe
                width="100%"
                height="400"
                style={{ border: 0 }}
                loading="lazy"
                allowFullScreen
                referrerPolicy="no-referrer-when-downgrade"
                src={`https://www.openstreetmap.org/export/embed.html?bbox=${organization.coordinates.lon - 0.01},${organization.coordinates.lat - 0.01},${organization.coordinates.lon + 0.01},${organization.coordinates.lat + 0.01}&layer=mapnik&marker=${organization.coordinates.lat},${organization.coordinates.lon}`}
                title="Карта местоположения"
              />
            </div>
          </div>
        )}

        {phone && (
          <div className="detail-section">
            <h2>Контакты</h2>
            <a
              href={getWhatsAppLink(phone, getPersonalizedTemplate(organization))}
              target="_blank"
              rel="noopener noreferrer"
              className="whatsapp-btn large"
            >
              📱 Связаться через WhatsApp
            </a>
            <p className="phone-number">{phone}</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default OrganizationDetailPage;
