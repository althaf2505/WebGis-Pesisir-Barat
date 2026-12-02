const express = require('express');
const { requireWriteAuth } = require('../middleware/auth');
const { makeCrudController } = require('../controllers/crudController');

function createCrudRouter(typeKey) {
  const router = express.Router();
  const ctrl = makeCrudController(typeKey);

  router.get('/', ctrl.list);
  router.get('/:id', ctrl.getById);
  router.post('/', requireWriteAuth, ctrl.create);
  router.put('/:id', requireWriteAuth, ctrl.update);
  router.delete('/:id', requireWriteAuth, ctrl.remove);

  return router;
}

module.exports = createCrudRouter;
