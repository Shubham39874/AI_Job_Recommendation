import { PuppeteerCrawler, Dataset, KeyValueStore, sleep } from 'crawlee';

const input = await KeyValueStore.getInput() || {};
const keyword = input.keyword || 'Data Scientist';
const location = input.location || 'India';
const limit = input.limit || 15;

const encodedKeyword = encodeURIComponent(keyword);
const encodedLocation = encodeURIComponent(location);
// Added 'f_TPR=r2592000' to only search for jobs posted in the LAST 30 DAYS (Active jobs!)
const startUrl = `https://www.linkedin.com/jobs/search/?keywords=${encodedKeyword}&location=${encodedLocation}&f_TPR=r604800`;

const crawler = new PuppeteerCrawler({
    async requestHandler({ page, request, log }) {
        log.info(`Scraping ACTIVE jobs for: ${keyword} in ${location}`);
        await sleep(3000); 

        // Scroll down to load more jobs dynamically
        await page.evaluate(() => window.scrollBy(0, document.body.scrollHeight));
        await sleep(2000);

        const jobs = await page.$$eval('.base-search-card__info', (cards, maxJobs) => {
            return cards.slice(0, maxJobs).map(card => {
                const parent = card.closest('li');
                
                const title = card.querySelector('.base-search-card__title')?.innerText.trim() || "Unknown Title";
                const company = card.querySelector('.base-search-card__subtitle')?.innerText.trim() || "Unknown Company";
                const jobLocation = card.querySelector('.job-search-card__location')?.innerText.trim() || "Unknown Location";
                
                // EXACT DIRECT APPLY LINK extraction
                const anchor = parent?.querySelector('a.base-card__full-link') || card.querySelector('a');
                let apply_link = anchor ? anchor.href : "";
                // Clean tracking parameters from the URL for a clean direct link
                if (apply_link.includes('?')) apply_link = apply_link.split('?')[0];

                // Extract posted time to ensure it is active
                const postedTime = card.querySelector('time')?.innerText.trim() || "Recently";

                return { 
                    job_title: title, 
                    company, 
                    location: jobLocation, 
                    apply_link, 
                    posted_time: postedTime,
                    // Note: LinkedIn search cards don't show full descriptions, so we match on title/metadata
                    description: title + " " + company 
                };
            }).filter(job => job.apply_link !== ""); // ONLY keep jobs with valid application links
        }, limit);

        log.info(`Successfully found ${jobs.length} open, actionable jobs!`);
        await Dataset.pushData(jobs);
    },
});

console.log('Starting advanced local background scraper...');
await crawler.run([startUrl]);
console.log('Scraping finished!');