# Spexbot

Spexbot är en discordbot designad för att förenkla kommunikationen mellan Styret och spexare på Discord.

## Funktioner

- [Vidarebefordra privata meddelanden](#vidarebefordra-privata-meddelanden) till en gemensam kanal för Styret.
- [Schemalägga meddelanden](#schemalägga-meddelanden) till valfri kanal, även i andra servrar som botten är med i.

## Vidarebefordra privata meddelanden

Skicka ett privat meddelande till botten så vidarebefordras det till en specificerad kanal i Styrets server.
Det ger spexare en samlad plats för att kontakta hela Styret privat.

## Schemalägga meddelanden

Med schemaläggning kan du skriva ett meddelande nu och låta botten posta det vid en senare tidpunkt, i en annan kanal eller server.

### Så använder du det

1. Skriv meddelandet i valfri kanal där du har tillgång till kommandot. Bilagor följer med.
2. Högerklicka på meddelandet (på mobil: håll in det) och välj **Appar → Spexbot → Schemalägg meddelande**.
3. Fyll i formuläret:
   - **Tid:** när meddelandet ska skickas, i formatet `ÅÅÅÅ-MM-DD TT:MM`, t.ex. `2026-12-24 08:00`. Tiden tolkas som svensk tid (Europe/Stockholm) och måste ligga i framtiden.
   - **Sparade kanaler:** en lista över kanaler som har använts tidigare.
   - **Ny kanal:** klistra in ett kanal-ID eller en kanallänk. Om du fyller i detta fältet används det i stället för listan. Kanalen sparas sedan så att den finns i listan nästa gång.
4. Du får en bekräftelse som bara du ser, med tid och kanal.

Botten måste ha behörighet att skicka meddelanden i målkanalen, och kanalen måste vara en textkanal eller en tråd.

Meddelandet skickas av botten, inte av dig, och kan komma upp till ungefär en halv minut efter angiven tid.

### Omnämnanden (pingar)

När ett meddelande skickas från en server till en annan fyller inte Discord i omnämnanden åt dig. Skriv därför `@namn` som vanlig text, så letar botten upp en roll eller medlem med det namnet i **målservern** och byter ut texten mot ett riktigt omnämnande när meddelandet schemaläggs.

- Roller och medlemmar matchas på namn, oavsett versaler och gemener. Namn med mellanslag fungerar, t.ex. `@Aktiv patet`.
- Om flera medlemmar eller roller har samma namn lämnas texten orörd, och botten säger till i bekräftelsen.
- Bekräftelsen listar vilka som kommer att pingas.
- `@everyone` och `@here` omvandlas inte.

### Misslyckade meddelanden

Om ett meddelande inte kan skickas (t.ex. för att botten har förlorat åtkomst till kanalen) markeras det som misslyckat i databasen, och det skickas inte om automatiskt. Om botten startas om precis när ett meddelande skickas markeras det också som misslyckat, eftersom det inte går att veta om det hann gå iväg. Det är för att undvika att samma meddelande postas två gånger.

Gamla meddelanden rensas bort automatiskt efter en tid: skickade efter 30 dagar och misslyckade efter 90 dagar.

## Planerade funktioner

- Schemaläggning
  - Lista och avbryta schemalagda meddelanden.
  - Möjlighet att välja egen tidszon och standardkanal för schemaläggning.
- Vidarebefordring
  - Ge personer smeknamn.
