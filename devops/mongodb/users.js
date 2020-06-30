use iquartic

db.users.update({},{$set:{"type":"Admin","role":"Admin"}},{multi:true})

db.runCommand( {
   collMod: "users",
   validator: { $jsonSchema: {
      bsonType: "object",
      required: ["username", "email", "password", "role", "type"],
      properties: {
        username: {
        	bsonType: "string",
        	description: "must be a string and is required"
        },
        email: {
         	bsonType: "string",
         	pattern: "/[a-z0-9\._%+!$&*=^|~#%{}/\-]+@([a-z0-9\-]+\.){1,}([a-z]{2,22})/",
         	description: "must be valid email"
        },
        role: {
        	enum: ["Admin", "OCR Specialist", "OCR Auditor", "RA Coder", "RA Auditor"],
        	description: "can only be one of the enum values and is required"
        },
        type: {
        	enum: ["Admin", "Reviewer"],
        	description: "can only be one of the enum values and is required"
        },
        password: {
        	bsonType: "string",
        	description: "must be a string and is not required"
        }
      }
   } },
   validationLevel: "strict"
} )

db.users.createIndex({'email':1},{unique: true })
db.users.createIndex({'username':1},{unique: true })
db.users.update({}, {$set:{"audit_frequency":"100%", "status":"Active"}}, {upsert: true, multi:true})