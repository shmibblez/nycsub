import { FeedMessage } from "../src/generated/proto/gtfs-realtime";
import { MTA_SUBWAY_FEED_URLS, MtaFeedKey } from "../src/config/feeds";
import { decodeNyct } from "../src/services/nyct-proto-decoder";
import { NyctStopTimeUpdate, NyctTripDescriptor } from "../src/generated/proto/gtfs-realtime-NYCT";

async function testFeed(key: MtaFeedKey) {
    console.log(`testing feed ${key}`);
    const url = MTA_SUBWAY_FEED_URLS[key];
    const response = await fetch(url);
    if (!response.ok) {
        throw new Error(`Failed to fetch feed: ${response.statusText}`);
    }

    const buffer = await response.arrayBuffer();
    const feed = FeedMessage.decode(new Uint8Array(buffer));

    console.log("Feed Timestamp:", new Date(Number(feed.header?.timestamp ?? 0) * 1000).toLocaleString());
    console.log("Total Entities:", feed.entity.length);
    console.log("--- Sample Upcoming Trips ---");

    // get first 5 feed messages
    const tripUpdates = feed.entity.filter(e => e.tripUpdate).slice(0, 5);

    // log
    for (const e of tripUpdates) {
        const trip = e.tripUpdate?.trip;
        const nextStop = e.tripUpdate?.stopTimeUpdate?.[0];
        const arrival = nextStop?.arrival?.time ? new Date(Number(nextStop.arrival.time) * 1000).toLocaleString() : "unknown";

        console.log(
            `routeId: ${trip?.routeId} | tripId: ${trip?.tripId} | next stop: ${nextStop?.stopId} | arrival: ${arrival}`
        );
    }

    // Count how many of each entity type exist in this snapshot
    const counts = feed.entity.reduce(
        (acc, e) => {
            if (e.tripUpdate) acc.tripUpdate++;
            if (e.vehicle) acc.vehicle++;
            if (e.alert) acc.alert++;
            return acc;
        },
        { tripUpdate: 0, vehicle: 0, alert: 0 }
    );
    console.log("--- Entity Info ---")
    console.log("Entity Counts:", counts);

    // Print one full sample of each present type
    const sampleTripUpdate = feed.entity.find((e) => e.tripUpdate);
    const sampleVehicle = feed.entity.find((e) => e.vehicle);
    const sampleAlert = feed.entity.find((e) => e.alert);

    if (sampleTripUpdate?.tripUpdate) {
        const tu = sampleTripUpdate.tripUpdate;
        const enrichedTripUpdate = {
            ...sampleTripUpdate,
            tripUpdate: {
                ...tu,
                trip: {
                    ...tu.trip,
                    _unknownFields: undefined,
                    nyctTripDescriptor: decodeNyct(tu.trip, NyctTripDescriptor),
                },
                stopTimeUpdate: tu.stopTimeUpdate.map((stu) => ({
                    ...stu,
                    _unknownFields: undefined,
                    nyctStopTimeUpdate: decodeNyct(stu, NyctStopTimeUpdate),
                })),
            },
        };
        console.log("\n=== TRIP UPDATE ===\n", JSON.stringify(enrichedTripUpdate, null, 2));
    }
    if (sampleVehicle?.vehicle) {
        const v = sampleVehicle.vehicle;
        const enrichedVehicle = {
            ...sampleVehicle,
            _unknownFields: undefined,
            vehicle: {
                ...v,
                _unknownFields: undefined,
                trip: v.trip ? {
                    ...v.trip,
                    _unknownFields: undefined,
                    nyctTripDescriptor: decodeNyct(v.trip, NyctTripDescriptor),
                } : undefined,
            },
        };
        console.log("\n=== VEHICLE ===\n", JSON.stringify(enrichedVehicle, null, 2));
    }
    if (sampleAlert) console.log("\n=== ALERT ===\n", JSON.stringify(sampleAlert, null, 2));

}

testFeed("ace").catch(err => {
    console.error("Error testing feed:", err);
});

/*
example output:

testing feed ace
Feed Timestamp: 12/8/2026, 1:29:30 AM
Total Entities: 124
--- Sample Upcoming Trips ---
routeId: A | tripId: 142200_A..S05R | next stop: undefined | arrival: unknown
routeId: A | tripId: 143100_A..S74R | next stop: H04S | arrival: 12/8/2026, 1:33:37 AM
routeId: A | tripId: 000200_A..N85X001 | next stop: A33N | arrival: 12/8/2026, 1:29:20 AM
routeId: A | tripId: 000800_A..N86X001 | next stop: A16N | arrival: 12/8/2026, 1:29:07 AM
routeId: A | tripId: 002050_A..S74X043 | next stop: A52S | arrival: 12/8/2026, 1:29:07 AM
--- Entity Info ---
Entity Counts: { tripUpdate: 62, vehicle: 62, alert: 0 }

=== TRIP UPDATE ===
 {
  "id": "000001A",
  "isDeleted": false,
  "tripUpdate": {
    "trip": {
      "tripId": "142200_A..S05R",
      "routeId": "A",
      "directionId": 0,
      "startTime": "23:42:30",
      "startDate": "20261207",
      "scheduleRelationship": 0,
      "nyctTripDescriptor": {
        "trainId": "1A 2342 207/LEF",
        "isAssigned": true,
        "direction": 3,
        "_unknownFields": {}
      }
    },
    "stopTimeUpdate": [],
    "timestamp": 0,
    "delay": 0,
    "_unknownFields": {}
  },
  "_unknownFields": {}
}

=== VEHICLE ===
 {
  "id": "000002A",
  "isDeleted": false,
  "vehicle": {
    "trip": {
      "tripId": "142200_A..S05R",
      "routeId": "A",
      "directionId": 0,
      "startTime": "23:42:30",
      "startDate": "20261207",
      "scheduleRelationship": 0,
      "nyctTripDescriptor": {
        "trainId": "1A 2342 207/LEF",
        "isAssigned": true,
        "direction": 3,
        "_unknownFields": {}
      }
    },
    "currentStopSequence": 48,
    "stopId": "A65S",
    "currentStatus": 1,
    "timestamp": 1796710947,
    "congestionLevel": 0,
    "occupancyStatus": 0,
    "occupancyPercentage": 0,
    "multiCarriageDetails": []
  }
}
 */