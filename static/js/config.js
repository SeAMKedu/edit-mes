const apis = {
    fea: "/api/fea",
    mfg: "/api/mfg",
};

const fms = {
    crane: {
        name: "crane",
        subprograms: {
            fromShelf: "FromShelf",
            toShelf: "ToShelf",
            fromLStat: "FromLStat",
            toLStat: "ToLStat",
            fromPBank: "FromPBank",
            toPBank: "ToPBank",
            fromMCent: "FromMCent",
            toMCent: "ToMCent",
        },
        shelfPrograms: ["FromShelf", "ToShelf"],
    },
    lstat: {
        name: "lstat",
        subprograms: {
            carrierIn: "CarrierIn",
            carrierOut: "CarrierOut",
            rotateCW: "RotateTableCW",
            rotateCCW: "RotateTableCCW",
        },
    },
    mcent: {
        name: "mcent",
        subprograms: {
            doorsClose: "DoorsClose",
            doorsOpen: "DoorsOpen",
            rotateCW: "RotateTableCW",
            rotateCCW: "RotateTableCCW",
        },
    },
    robot: {
        name: "robot",
        subprograms: {
            fromEPallet: "FromEPallet",
            toEPallet: "ToEPallet",
            fromMPallet: "FromMPallet",
            toMPallet: "ToMPallet",
            fromMVision: "FromMVision",
            toMVision: "ToMVision",
        },
    },
};

const mfg = {
    status: {
        pending: "Pending",
        queued: "Queued",
        running: "Running",
        finished: "Finished",
        error: "Error"
    }
};

const products = {
    phone: {
        name: "Cell Phone",
        workcycle: {
            name: "assembly",
            steps: 5,
        },
    },
    support: {
        name: "Support",
        workcycle: {
            name: "machining",
            steps: 21,
        }
    },
};