# Photo colour checks

Wall and roof colours of the country-wide style packs, checked against photographs from Wikimedia Commons.
Checked so far (December 2026): France, Mexico and Japan (the pilot); Italy, Poland, the Netherlands, India, China, Indonesia, Türkiye, Egypt, Nigeria, Viet Nam, Thailand, the Philippines, Pakistan, Bangladesh, South Korea, Russia, Ukraine, Romania, Czechia, Greece, Portugal, Austria, Belgium, Sweden, Norway, Finland, Hungary, Argentina, Chile, Colombia, Peru, South Africa, Kenya, Morocco, Algeria, Iran, Saudi Arabia, Malaysia, Sri Lanka, Venezuela, Ecuador, Bolivia, Uruguay, Guatemala, the Dominican Republic, Ireland, Denmark, Slovakia, Croatia, Serbia, Bulgaria, Estonia, Latvia, Lithuania, Slovenia, Bosnia and Herzegovina, Albania, Georgia, Armenia, Azerbaijan, Kazakhstan, North Macedonia, Montenegro, Israel, Tunisia, Ghana, Tanzania, Uganda, Ethiopia, Senegal, Côte d'Ivoire, Cameroon, Mozambique, Zambia, Zimbabwe, Angola, Namibia, Botswana, Rwanda, Malawi, Madagascar, Jordan, Lebanon, Iraq, Kuwait, Qatar, Oman, Costa Rica, Panama, Honduras, El Salvador, Nicaragua, Cuba, Paraguay, Jamaica, Haiti, Nepal, Cambodia, Laos, Taiwan, Singapore, Myanmar, Mongolia, Uzbekistan, Kyrgyzstan, Iceland, Cyprus, Malta, Moldova, Tajikistan, Afghanistan, Fiji, Papua New Guinea, Solomon Islands, Vanuatu, Samoa, Tonga, Burkina Faso, DR Congo, Libya, Mali, Sudan, Yemen, the United Arab Emirates and Belarus: all 128 country packs. For Côte d'Ivoire and Kuwait the photographs were too thin to change any colour. The provenance file of each country lists every photo downloaded; the note says which were sampled.

## Method
- **Choosing photos:** files were listed from Commons categories of houses, row houses, apartment buildings, shops and farms in each country, through the Commons API. Ordinary streets were chosen over landmarks; night, interior and heavily edited photos were skipped.
- **Fetching:** one client, at most one request every 5 seconds, identifying itself with the project's address. It was set to stop at the first refusal. 800 px thumbnails only, at most 40 photos a country.
- **Measuring:** colours were averaged in linear light over boxes on sunlit, matte parts of walls and roofs, avoiding shadow, glare and windows, then converted back to sRGB. Because exposure and sky light vary, lightness is uncertain by about ±10%.
- **Applying:** the packs were changed where the photos show a clear difference from the pack's palette. Classes with few photos (shops, offices, industry) are left as they were. A change resting on a single photo goes in at half strength.
- **Extending:** a correction made to one look is then copied to the other looks of the same class whose palette was identical to the corrected look's original, unless the country note holds that look unchanged. Without this, two houses sharing one roof palette could end up with different roofs.

## Files
- `<ISO3>.md`: what was fetched, the measured colours by class, the proposed palettes with reasons, and what the photos cannot settle.
- `<ISO3>-photos.csv`: each photo's Commons page, image URL, sha1, licence and author.

The photographs, contact sheets and sample boxes the notes mention (`sheets/`, `api/`) stay in the maintainers' data folder. They are not in the repository; the provenance files identify every photo.
