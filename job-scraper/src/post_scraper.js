import { PuppeteerCrawler, Dataset, KeyValueStore, sleep } from 'crawlee';

const input = await KeyValueStore.getInput() || {};
const keyword = input.keyword || 'hiring data scientist';
const location = input.location || 'India';

// LinkedIn search URL specifically for POSTS (Content)
const startUrl = `https://www.linkedin.com/search/results/content/?keywords=${encodeURIComponent(keyword + " " + location)}&sortBy=%22date_posted%22`;

const crawler = new PuppeteerCrawler({
    async requestHandler({ page, request, log }) {
        log.info(`Scraping hiring POSTS for: ${keyword}`);
        await sleep(5000); // Posts take longer to load

        // Scroll to load posts
        for (let i = 0; i < 3; i++) {
            await page.evaluate(() => window.scrollBy(0, window.innerHeight));
            await sleep(2000);
        }

        const posts = await page.$$eval('.feed-shared-update-v2', (cards) => {
            return cards.map(card => {
                // Get the name of the person posting
                const author = card.querySelector('.update-components-actor__name')?.innerText.trim() || "Unknown Author";
                // Get their headline (e.g., "Talent Acquisition at JPMC")
                const headline = card.querySelector('.update-components-actor__description')?.innerText.trim() || "";
                // Get the actual post text
                const text = card.querySelector('.feed-shared-update-v2__commentary')?.innerText.trim() || "";
                // Get link to the post
                const post_link = card.querySelector('.update-components-actor__container-link')?.href || "";
                
                return { type: "post", author, headline, description: text, apply_link: post_link };
            }).filter(post => post.description.toLowerCase().includes("hiring"));
        });

        log.info(`Found ${posts.length} hiring posts!`);
        await Dataset.pushData(posts);
    },
});

await crawler.run([startUrl]);