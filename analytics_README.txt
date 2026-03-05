# FRA Analytics/Monitoring Dashboard (for authorities)
# This file documents the APIs and data sources to be used for real satellite/government data integration.

## Open Government/Satellite Data Sources (India)

- Open Government Data Platform India: https://www.data.gov.in/
- Bharatmaps (NIC): http://bharatmaps.gov.in/
- National Remote Sensing Centre (NRSC) Land Use/Land Cover (LULC) WMS: [see OSM wiki]
- Decadal LULC India: https://daac.ornl.gov/VEGETATION/guides/Decadal_LULC_India.html

## Open Satellite APIs (Global/India)

- EOSDA LandViewer: https://eos.com/blog/free-satellite-imagery-sources/
- Agromonitoring API: https://agromonitoring.com/
- Google Earth Engine: https://developers.google.com/earth-engine/
- NICFI Tropical Forest Monitoring: https://developers.google.com/earth-engine/datasets/catalog/projects_planet-nicfi_assets_basemaps_asia

## Analytics to Show (for each area/village/parcel):

- NDVI (Normalized Difference Vegetation Index) trend (satellite)
- Forest cover change/loss (satellite)
- Water body change (satellite)
- Asset change (ponds, agri, forest)
- Compliance with FRA claims (overlay with government boundaries)
- Alerts (deforestation, encroachment, water loss)

## Next Steps
- Integrate a new analytics dashboard tab in index.html
- Fetch NDVI and forest cover from open APIs for each village/parcel (simulate if API not set)
- Visualize with time-series charts (use Chart.js)
- Add alert/summary panel for authorities

# This README documents the plan and sources. See code for implementation.
