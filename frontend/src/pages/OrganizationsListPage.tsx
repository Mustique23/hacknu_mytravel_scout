import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../api';
import { Organization, LeadTemperature } from '../types';
import { getLeadTemperature, getLeadColor, getLeadLabel, getWhatsAppLink, getPersonalizedTemplate } from '../utils';

const OrganizationsListPage: React.FC = () => {
  const navigate = useNavigate();
  const [organizations, setOrganizations] = useState<Organization[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [cityFilter, setCityFilter] = useState('');
  const [temperatureFilter, setTemperatureFilter] = useState<LeadTemperature | ''>('');

  useEffect(() => {
    loadOrganizations();
  }, []);

  const loadOrganizations = async () => {
    try {
      const response = await api.getOrganizations({ limit: 100 });
      setOrganizations(response.data);
    } catch (error) {
      console.error('Error loading organizations:', error);
    } finally {
      setLoading(false);
    }
  };

  const filteredOrganizations = organizations.filter((org) => {
    const matchesSearch = !searchTerm ||
      org.name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      org.city?.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesCity = !cityFilter || org.city === cityFilter;

    const matchesTemperature = !temperatureFilter || getLeadTemperature(org) === temperatureFilter;

    return matchesSearch && matchesCity && matchesTemperature;
  });

  const cities = Array.from(new Set(organizations.map(o => o.city).filter(Boolean)));

  if (loading) {
    return <div className="loading">Загрузка...</div>;
  }

  return (
    <div className="page">
      <header className="header">
        <h1>Объекты недвижимости</h1>
        <div className="nav-links">
          <button onClick={() => navigate('/stats')}>Статистика</button>
        </div>
      </header>

      <div className="filters">
        <input
          type="text"
          placeholder="Поиск по названию или городу..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="search-input"
        />

        <select
          value={cityFilter}
          onChange={(e) => setCityFilter(e.target.value)}
          className="filter-select"
        >
          <option value="">Все города</option>
          {cities.map(city => (
            <option key={city} value={city || ''}>{city}</option>
          ))}
        </select>

        <select
          value={temperatureFilter}
          onChange={(e) => setTemperatureFilter(e.target.value as LeadTemperature | '')}
          className="filter-select"
        >
          <option value="">Все лиды</option>
          <option value="hot">Горящие</option>
          <option value="warm">Теплые</option>
          <option value="cold">Холодные</option>
        </select>
      </div>

      <div className="organizations-grid">
        {filteredOrganizations.map((org) => {
          const temp = getLeadTemperature(org);
          const phone = org.contacts?.phones?.[0];

          return (
            <div
              key={org.organization_id}
              className="org-card"
              onClick={() => navigate(`/organization/${org.organization_id}`)}
            >
              <div className="org-image">
                {org.photos?.[0] ? (
                  <img
                    src={org.photos[0]}
                    alt={org.name}
                    onError={(e) => {
                      e.currentTarget.style.display = 'none';
                      const parent = e.currentTarget.parentElement;
                      if (parent && !parent.querySelector('.no-image')) {
                        const noImage = document.createElement('div');
                        noImage.className = 'no-image';
                        noImage.textContent = 'Нет фото';
                        parent.appendChild(noImage);
                      }
                    }}
                  />
                ) : (
                  <div className="no-image">Нет фото</div>
                )}
              </div>

              <div className="org-content">
                <div className="org-header">
                  <h3>{org.name}</h3>
                  <span
                    className="lead-badge"
                    style={{ backgroundColor: getLeadColor(temp) }}
                  >
                    {getLeadLabel(temp)}
                  </span>
                </div>

                <p className="org-city">{org.city || 'Город не указан'}</p>

                {org.reviews && (
                  <div className="org-rating">
                    <span className="rating-stars">★</span>
                    <span>{org.reviews.rating?.toFixed(1)}</span>
                    <span className="rating-count">({org.reviews.count} отзывов)</span>
                  </div>
                )}

                {phone && (
                  <a
                    href={getWhatsAppLink(phone, getPersonalizedTemplate(org))}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="whatsapp-btn"
                    onClick={(e) => e.stopPropagation()}
                  >
                    📱 WhatsApp
                  </a>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {filteredOrganizations.length === 0 && (
        <div className="no-results">
          Ничего не найдено. Попробуйте изменить фильтры.
        </div>
      )}
    </div>
  );
};

export default OrganizationsListPage;
