import { createReadStream } from 'fs';
import { createInterface } from 'readline';

function extraire(ligne) {
    const champs = [];
    let courant = '';
    let entreGuillemets = false;

    for (const c of ligne) {
        if (c === '"') {
            entreGuillemets = !entreGuillemets;
        } else if (c === ',' && !entreGuillemets) {
            champs.push(courant);
            courant = '';
        } else {
            courant += c;
        }
    }
    champs.push(courant);
    return champs;
}

function heureEnSecondes(heure) {
    const [h, m, s] = heure.split(':').map(Number);
    return h * 3600 + m * 60 + s;
}

const lecteurLigneMetro = createInterface({ input: createReadStream('Version2_Version3/routes.txt'), crlfDelay: Infinity });
const lignesMetro = new Map();
let entete = null;

for await (const ligne of lecteurLigneMetro) {
    const champs = extraire(ligne);
    if (entete === null) {
        entete = champs;
        continue;
    }

    const r = {};

    entete.forEach((nomChamp, index) => {
        r[nomChamp] = champs[index];
    });


    if (r.route_type === '1' && r.agency_id === 'IDFM:Operator_100') {
        lignesMetro.set(r.route_id, r.route_short_name);
    }
}
console.log(lignesMetro.size);

const lecteurTrip = createInterface({ input: createReadStream('Version2_Version3/trips.txt'), crlfDelay: Infinity });
const trips = new Map();
entete = null;


for await (const ligne of lecteurTrip) {
    const champs = extraire(ligne);
    if (entete === null) {
        entete = champs;
        continue;
    }

    const t = {};

    entete.forEach((nomChamp, index) => {
        t[nomChamp] = champs[index];
    });

    if (lignesMetro.has(t.route_id)) {
        trips.set(t.trip_id, lignesMetro.get(t.route_id));
    }
}
console.log(trips.size);

const lecteurStopTime = createInterface({ input: createReadStream('Version2_Version3/stop_times.txt'), crlfDelay: Infinity });
entete = null;
const stopTimes = new Map();

for await (const ligne of lecteurStopTime) {
    const champs = extraire(ligne);
    if (entete === null) {
        entete = champs;
        continue;
    }

    const stopTime = {};

    entete.forEach((nomChamp, index) => {
        stopTime[nomChamp] = champs[index];
    });

    if (trips.has(stopTime.trip_id)) {
        if (!stopTimes.has(stopTime.trip_id)) {
            stopTimes.set(stopTime.trip_id, []);
        }
        stopTimes.get(stopTime.trip_id).push({
            sequence: parseInt(stopTime.stop_sequence),
            stop_id: stopTime.stop_id,
            arrival_time: heureEnSecondes(stopTime.arrival_time),
            departure_time: heureEnSecondes(stopTime.departure_time)
        });
    }
}
for (const arrets of stopTimes.values()) {
    arrets.sort((a, b) => a.sequence - b.sequence);
}


console.log(stopTimes.size);

const lecteurStop = createInterface({ input: createReadStream('Version2_Version3/stops.txt'), crlfDelay: Infinity });
entete = null;
const stops = new Map();

for await (const ligne of lecteurStop) {
    const champs = extraire(ligne);
    if (entete === null) {
        entete = champs;
        continue;
    }

    const st = {};

    entete.forEach((nomChamp, index) => {
        st[nomChamp] = champs[index];
    });

    stops.set(st.stop_id, {
        stop_name: st.stop_name,
        stop_lat: parseFloat(st.stop_lat),
        stop_lon: parseFloat(st.stop_lon),
        stop_parent_station: st.parent_station
    });
}

console.log(stops.size);