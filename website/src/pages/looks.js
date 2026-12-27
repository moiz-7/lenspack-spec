import Layout from '@theme/Layout';
import {usePluginData} from '@docusaurus/useGlobalData';
import styles from './looks.module.css';

export default function Looks() {
  const {looks} = usePluginData('catalogue');
  return (
    <Layout title="Looks" description="Every look in the LensPack catalogue.">
      <main className="container margin-vert--lg">
        <h1>Looks</h1>
        <ul className={styles.grid}>
          {looks.map((look) => (
            <li key={look.id}>
              {look.thumbnail
                ? <img src={look.thumbnail} alt="" loading="lazy" />
                : <div className={styles.blank} />}
              <h2>{look.name}</h2>
              <p>{look.summary}</p>
              <p className={styles.credit}>{look.author} · {look.license}</p>
              <p className={styles.actions}>
                {look.id.startsWith('@') && <a href={`lens://look/${look.id}`}>Open in Lens</a>}
                <a href={look.file} download>Download</a>
              </p>
            </li>
          ))}
        </ul>
      </main>
    </Layout>
  );
}
